"""Fronius Wattpilot by Lutarym."""

from __future__ import annotations

import logging

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .api import WattpilotAPI
from .const import (
    ATTR_PROPERTY,
    ATTR_VALUE,
    CONF_HOST,
    CONF_PASSWORD,
    DOMAIN,
    RFID_ALWAYS_ENABLED,
    SERVICE_SET_PROPERTY,
)
from .coordinator import WattpilotCoordinator
from .entity import geraetekennung

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
    Platform.TEXT,
]

SET_PROPERTY_SCHEMA = vol.Schema({
    vol.Required("device_id"): cv.string,
    vol.Required(ATTR_PROPERTY): cv.string,
    vol.Required(ATTR_VALUE): vol.Any(str, int, float, bool),
})


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Richtet einen Wattpilot aus einem Konfigurationseintrag ein."""
    api = WattpilotAPI(hass, entry.data[CONF_HOST], entry.data[CONF_PASSWORD])
    coordinator = WattpilotCoordinator(hass, api, entry)
    await coordinator.async_connect()

    entry.runtime_data = coordinator

    # RFID-Entitaeten, die eine fruehere Fassung deaktiviert hat, vor dem
    # Anlegen der Entitaeten wieder einschalten.
    _rfid_entitaeten_einschalten(hass, entry, coordinator)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Eintraege aus frueheren Fassungen entfernen, die jetzt nicht mehr
    # angelegt werden. Home Assistant laesst sie sonst dauerhaft als
    # "Nicht verfuegbar" in der Liste stehen.
    _entfernte_altlasten(hass, entry, coordinator)

    # Ab jetzt loest eine geaenderte Kartenliste ein Neuladen aus, damit
    # neu angelernte RFID-Karten ihre Entitaeten bekommen.
    coordinator.markiere_setup_abgeschlossen()

    # Wird die Einstellung geaendert, muss neu geladen werden, damit die
    # Entitaetenliste neu aufgebaut wird.
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))

    _register_services(hass)
    return True


def _rfid_entitaeten_einschalten(
    hass: HomeAssistant,
    entry: ConfigEntry,
    coordinator: WattpilotCoordinator,
) -> None:
    """Schaltet die RFID-Entitaeten ein, die frueher ab Werk aus waren.

    Gemeint sind die Kartenliste und die laufende Transaktion. Neue
    Eintraege sind ab dieser Fassung ohnehin aktiv. Bestehende Eintraege
    behalten in Home Assistant aber ihren alten Zustand, deshalb werden
    sie hier einmalig eingeschaltet.

    Eingeschaltet wird nur, was die Integration selbst deaktiviert hat.
    Hat der Nutzer eine Entitaet von Hand deaktiviert, bleibt sie aus.
    """
    registry = er.async_get(hass)
    kennung = geraetekennung(coordinator)
    gesucht = {f"{kennung}_{schluessel}" for schluessel in RFID_ALWAYS_ENABLED}

    for eintrag in er.async_entries_for_config_entry(registry, entry.entry_id):
        if eintrag.unique_id not in gesucht:
            continue
        if eintrag.disabled_by is not er.RegistryEntryDisabler.INTEGRATION:
            continue
        _LOGGER.info("Schalte die Entitaet %s ein", eintrag.entity_id)
        registry.async_update_entity(eintrag.entity_id, disabled_by=None)


def _entfernte_altlasten(
    hass: HomeAssistant,
    entry: ConfigEntry,
    coordinator: WattpilotCoordinator,
) -> None:
    """Loescht Registereintraege, die nicht mehr angelegt werden.

    Das betrifft zwei Faelle: Entitaeten aus aelteren Fassungen dieser
    Integration und Werte, die das Geraet gar nicht liefert.

    Wurde die Verfuegbarkeitspruefung abgeschaltet oder hat sie nichts
    erkannt, wird nichts geloescht. Sonst koennte ein einmaliger
    Aussetzer beim Verbinden den Verlauf einer Entitaet vernichten.
    """
    if not coordinator.filter_entities or not coordinator.available_keys:
        return

    if not coordinator.angelegte_kennungen:
        _LOGGER.debug("Keine Entitaeten angelegt, es wird nicht aufgeraeumt")
        return

    registry = er.async_get(hass)
    veraltet = [
        eintrag
        for eintrag in er.async_entries_for_config_entry(registry, entry.entry_id)
        if eintrag.unique_id not in coordinator.angelegte_kennungen
    ]

    for eintrag in veraltet:
        _LOGGER.info(
            "Entferne nicht mehr vorhandene Entitaet %s", eintrag.entity_id
        )
        registry.async_remove(eintrag.entity_id)

    if veraltet:
        _LOGGER.info(
            "%s veraltete Entitaeten entfernt", len(veraltet)
        )


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Entlaedt einen Konfigurationseintrag."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    coordinator: WattpilotCoordinator | None = getattr(
        entry, "runtime_data", None
    )
    if coordinator is not None:
        await coordinator.async_shutdown_connection()

    # War das der letzte Wattpilot, wird auch der Dienst wieder
    # abgemeldet. Sonst bliebe er in der Oberflaeche stehen und liefe
    # beim Aufruf ins Leere.
    uebrig = [
        e
        for e in hass.config_entries.async_entries(DOMAIN)
        if e.entry_id != entry.entry_id
    ]
    if not uebrig and hass.services.has_service(DOMAIN, SERVICE_SET_PROPERTY):
        hass.services.async_remove(DOMAIN, SERVICE_SET_PROPERTY)

    return unloaded


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Laedt einen Konfigurationseintrag neu, wenn sich Einstellungen aendern.

    Das Neuladen wird eingeplant statt sofort ausgefuehrt. Ein Neuladen
    direkt aus dem Listener heraus kann sich sonst selbst blockieren,
    weil der Listener waehrend des Entladens noch laeuft.

    Aeltere Home-Assistant-Fassungen kennen das Einplanen noch nicht.
    Fuer die wird direkt neu geladen.
    """
    einplanen = getattr(hass.config_entries, "async_schedule_reload", None)
    if einplanen is not None:
        einplanen(entry.entry_id)
        return
    await hass.config_entries.async_reload(entry.entry_id)


def _register_services(hass: HomeAssistant) -> None:
    """Registriert den Dienst zum Setzen beliebiger Properties."""
    if hass.services.has_service(DOMAIN, SERVICE_SET_PROPERTY):
        return

    async def handle_set_property(call: ServiceCall) -> None:
        """Setzt eine beliebige Property auf dem gewaehlten Geraet."""
        device_id = call.data["device_id"]
        registry = dr.async_get(hass)
        device = registry.async_get(device_id)
        if device is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_device",
                translation_placeholders={
                    "device_id": str(device_id),
                },
            )

        for entry_id in device.config_entries:
            entry = hass.config_entries.async_get_entry(entry_id)
            if entry is None or entry.domain != DOMAIN:
                continue
            if entry.state is not ConfigEntryState.LOADED:
                raise ServiceValidationError(
                    translation_domain=DOMAIN,
                    translation_key="not_loaded",
                )
            coordinator: WattpilotCoordinator = entry.runtime_data
            try:
                await coordinator.async_set_property(
                    call.data[ATTR_PROPERTY], call.data[ATTR_VALUE]
                )
            except Exception as err:  # noqa: BLE001
                raise HomeAssistantError(
                    translation_domain=DOMAIN,
                    translation_key="set_property_failed",
                    translation_placeholders={
                        "property": str(call.data[ATTR_PROPERTY]),
                        "error": str(err),
                    },
                ) from err
            return

        raise ServiceValidationError(
            translation_domain=DOMAIN,
            translation_key="wrong_device",
            translation_placeholders={
                "domain": DOMAIN,
                "device_id": str(device_id),
            },
        )

    hass.services.async_register(
        DOMAIN,
        SERVICE_SET_PROPERTY,
        handle_set_property,
        schema=SET_PROPERTY_SCHEMA,
    )
