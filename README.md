# Fronius Wattpilot by Lutarym

**English** · [Deutsch](README.de.md) · [Français](README.fr.md) · [日本語](README.ja.md)

Home Assistant integration for local communication with the Fronius Wattpilot.

No Fronius account and no cloud connection are needed.

## Scope

The integration knows **254 entities**. Only those that your device actually reports are created.

### Active by default

Only what you need every day is active. Eight fixed entities:

| Entity | Kind | Meaning |
|---|---|---|
| Car State | Sensor | No car, Charging, Connected waiting, Charging complete |
| Car connected | Yes/No | whether a car is attached to the cable |
| Logic Mode | Select | Standard, Eco Mode, Next Trip Mode |
| Charging Current | Number | 6 to 32 A |
| Charging Power Total | Sensor | current charging power in W |
| Energy Counter Total | Sensor | meter reading, suitable for the energy dashboard |
| Energy Counter Since Start | Sensor | energy of the current charge |
| Error State | Sensor | plain text, for example overcurrent or overtemperature |

In addition there are the entities for the RFID chips: one per chip for the total counter, the last charge and the charging process, plus the active card once. They are only created if chips are stored in the device. **Registered Cards** and **Transaction** are also active by default. Details are in the section on the RFID chips.

All other entities exist but are disabled. To enable them go to Settings, Devices & services, Entities: search for the entity, click it, gear icon, switch on Enabled.

### Available but disabled

### Charging and control

| Function | Type | Property |
|---|---|---|
| Charging current | Number, 6 to 32 A | `amp` |
| Maximum current limit | Number | `ama` |
| Minimum charging current | Number | `mca` |
| Charging mode | Select: Default, Awattar, AutomaticStop | `lmo` |
| Force State | Select: Neutral, Off, On | `frc` |
| Phase switching | Select: Auto, 1 phase, 3 phases | `psm` |
| Force single phase | Switch | `fsp` |
| Access control | Select: Open, Wait | `acs` |
| Cable lock | Select: Normal, AutoUnlock, AlwaysLock | `ust` |
| Charging energy limit | Number in Wh | `dwo` |
| Car state | Sensor: Idle, Charging, WaitCar, Complete, Error | `car` |
| Charging reason | Sensor with 25 plain text states | `modelStatus` |
| Error state | Sensor with plain text | `err` |
| Allowed current of the car | Sensor in A | `acu` |
| Charging allowed | Binary sensor | `alw` |

The **Force State** is the way to start or stop charging immediately. `On` forces charging, `Off` prevents it, `Neutral` leaves the decision to the charging mode that is set.

### Measurements

Voltage, current, power and power factor for all three phases and the neutral conductor, plus frequency, temperature sensors, total energy, stored total energy and energy since plug-in.

### RFID and transponders

| Function | Type | Property |
|---|---|---|
| Registered cards | Sensor, number with a list in the attributes, active by default. Only on devices that report the list `cards` | `cards` |
| Active transaction | Number, can be set, active by default | `trx` |
| Chip entities | Per chip total energy, last charge energy and charging | from `cards` or from `c0n` to `c9n`, `c0e` to `c9e`, `c0i` to `c9i` |

With `trx` a charge can be released without physically holding the card to the device. `0` means without a card, `1` is the first card, `2` the second and so on.

The entities for the individual cards are created at start-up based on the cards that actually exist. After adding or deleting a card the integration has to be reloaded.

### PV surplus and inverter

Surplus charging on and off, starting power, stop hysteresis, threshold for switching to three phases, phase hysteresis, zero feed-in with offset, and battery limit.

The Fronius inverter additionally provides PV power, grid draw, battery power, battery charge level and the respective averages.

### Awattar and dynamic prices

Country, maximum price, current market price with start and end time, complete price list in the attributes, and whether dynamic prices are used.

### Load management

Load management on and off, static or dynamic type, total current of the group, group ID, priority, priority offset, fallback current and load mapping.

### Schedules

The charging schedules for weekdays, Saturday and Sunday are shown with their control mode and the complete time ranges in the attributes.

### Device and diagnostics

Firmware, serial number, model, display name, WiFi signal strength, time, uptime, restart counter and a button for restarting.

## Charging modes

In its documentation Fronius calls the three charging modes **Standard**, **Eco Mode** and **Next Trip Mode**. They have exactly the same names in this integration.

The underlying API definition uses internal names for them (Default, Awattar, AutomaticStop). They are translated here to the names from the Fronius app so that the display matches what you know from the device.

For starting or stopping immediately regardless of the mode there is also the entity **Force State**. It is disabled by default.

## RFID chips and assignment to the car

If you charge several cars, you can assign an NFC chip to each. The Wattpilot then keeps a separate energy counter for each chip, and the integration turns them into entities.

### What is created

Three entities are created for each learned chip. The chip name from the Wattpilot app is part of the name, so the values are directly assigned to the car. If the chip is called "Zoe" in the app, they are:

| Entity | Meaning |
|---|---|
| Zoe total energy | Counter of the chip over all charges, kept by the Wattpilot |
| Zoe last charge energy | Energy of the current or most recent charge with this chip |
| Zoe charging | Yes, as long as this chip holds the transaction and current is actually flowing |

In addition there is **Active RFID card** once. It shows the name of the chip that was just held to the device. When charging without a chip, or when nothing is charging, it stays empty, and the details are in the attributes.

All these entities are active right away.

### For the energy dashboard

Use **total energy** of each chip. This is the counter of the Wattpilot itself and continues over all charges.

**Last charge energy** deliberately has no state class and therefore does not appear in the energy dashboard. The value falls back to zero at the start of each charge, so it is not suitable as a meter reading for long-term statistics.

### Two ways of reporting chips

Depending on the firmware, the Wattpilot reports the chips in two ways:

| Form | Key | Content |
|---|---|---|
| List | `cards` | a list with name, energy and ID per chip |
| Individual keys | `c0n` to `c9n`, `c0e` to `c9e`, `c0i` to `c9i` | Name, energy in Wh and whether an ID is stored, with a separate key for each chip |

The key list of the go-e API v2 contains the individual keys from firmware 60.0 and marks `cards` as removed there. From version 2.9.0 the integration reads both forms. Up to 2.8.0 only the list was read. For a device with individual keys no chip entities were therefore created.

Devices with individual keys do not have the sensor **Registered Cards** because the device does not report the list. The chips then appear directly as their own entities.

### How the assignment works

The Wattpilot only reports two things: the list of stored chips and which of them currently holds the transaction. There is no counter per chip and charge.

The integration therefore remembers by itself how much energy has flowed while a certain chip holds the transaction. After unplugging, the value stays until the same chip is used for charging again. It is kept across restarts of Home Assistant.

When charging without a chip, the energy is not added to any chip counter. This is the same in the Wattpilot.

### If no chip entities appear

When connecting, the Wattpilot sends its state in several partial messages. The underlying library, however, reports the connection as ready as soon as any change message arrives, even if partial messages are still on their way.

The integration therefore waits until the list of reported values no longer changes over several passes, for twenty seconds at most. This way, late values such as the chip list are no longer lost.

If the Wattpilot only reports a value later, for example because a function has just been switched on, it counts as available permanently from then on.

If entities are still missing, the diagnostics help: go to Settings, Devices & services and choose **Download diagnostics** on the device. The file shows which values the device reported, what the chip list looks like and which entities were skipped because nothing was reported. Under `rfid`, the entry `kartenformat` shows in which form the device reports the chips: `cards` for the list, `einzelschluessel` for `c0n` and following. If it is empty, the device reports no chips.

### Learning new chips

Chips are learned in the Wattpilot app, not in Home Assistant.

Nothing else needs to be done afterwards: the integration notices that the chip list has changed and reloads itself so that the new chip gets its entities. The same applies when a chip is renamed or deleted.

Renaming only changes the display name. The unique ID follows the position of the chip in the device, so the previous history is kept.

### Releasing without a chip

The entity **Transaction** can also set the transaction without physically holding a chip to the device. Zero means without a chip, one is the first chip, two the second. It is active by default.

### Active by default

**Transaction** and **Registered Cards** are active by default from version 2.9.0. If they were still disabled from an earlier version, the integration enables them at the first start. Home Assistant then reloads the integration once. If someone has disabled one of the two entities themselves, it stays off.

### Unit of the chip counters

The API definition states no unit for the counter per chip. For the individual keys `c0e` to `c9e`, the key list of the go-e API v2 explicitly states Wh. The same unit is assumed for the list `cards`.

Please compare once with the display in the Wattpilot app. If it does not match, `CARD_ENERGY_UNIT` in `const.py` is the place to change it.

## What the Wattpilot does not provide

The Wattpilot reads **no data from the car**. There is no charge level and no range of the car.

The fields vehicle type (`ct`) and vehicle consumption (`cco`) are free text that you enter yourself. According to the API definition they are stored only for the app.

The value `fbuf_akkuSOC` is the charge level of the **PV home battery** on the Fronius inverter, not that of the car.

From the car only the connection state (`car`), the current the car may draw (`acu`) and the current rating of the cable (`cbl`) are available.

## Service: set a parameter

For parameters without their own entity there is the service `fronius_wattpilot_lutarym.set_property`.

```yaml
action: fronius_wattpilot_lutarym.set_property
data:
  device_id: <your Wattpilot>
  property: amp
  value: 16
```

## Only existing entities

When connecting, the integration checks which values your Wattpilot actually reports. Entities are only created for those.

This makes sense because not every device provides all values. Without a connected Fronius inverter there are no PV values, without load management no group values, and depending on the firmware some details are missing completely.

This keeps the entity list limited to what really exists in your installation.

### How the check works

The Wattpilot sometimes reports its state in several partial messages. After connecting, the integration therefore waits until no new values arrive, for eight seconds at most. Only then is it decided which entities are created.

For composite values it is also checked whether the individual value really exists. If your device reports only the three voltages in the array of measurements, only these three entities are created and not the other thirteen.

Values that are reported but currently empty count as available. The active transaction, for example, is empty as long as no card is used. The entity is created anyway.

If the device unexpectedly reports nothing at all, all entities are created as a precaution and a warning is written to the log.

### Switching it off

Under Settings, Devices & services, choose **Configure** on the integration to switch the check off. Then all 254 possible entities are created again.

After the change the integration reloads automatically.

### Cleaning up old entities

Home Assistant does not delete entities by itself when an integration no longer creates them. They stay in the list as **Unavailable**.

The integration removes these leftovers automatically at start-up. Two cases are affected: entities from older versions of this integration and values your device does not provide.

To be safe, nothing is deleted if the availability check is switched off, if the device reported nothing at all when connecting, or if no entity was created at all. A single dropout while connecting should not destroy the history of an entity.

What was removed is written to the log.

### Why some values are missing

Not every value exists on every device. Three examples that the API definition explicitly lists as device-specific: current deviation, power deviation and age of the inverter data only exist on another device variant, not on the Fronius Wattpilot.

Which values your device reports is shown in the log when debugging is switched on.

## Languages

The integration is completely translated into **German, English, French and Japanese**.

All 254 entity names, the state values of the select lists and status sensors, the setup dialog and the description of the service are translated.

The language follows the language setting of your Home Assistant user account. It can be changed in the user profile at the bottom left.

Purely technical identifiers stay untranslated, such as the restart reasons of the microcontroller or the flash modes. They only appear on diagnostic entities that are disabled by default.

The translations are in `custom_components/fronius_wattpilot_lutarym/translations/` and can be adjusted there.

## Installation

### HACS

Add this GitHub repository as a custom repository with the category `Integration` and install it.

### Manual

Copy the folder `custom_components/fronius_wattpilot_lutarym` to `/config/custom_components/`.

Then restart Home Assistant and add the integration **Fronius Wattpilot by Lutarym** under Settings, Devices & services.

## Setup

Only the local IP address and the Wattpilot password are needed. The password is the one set in the Wattpilot app.

### Changing the connection later

If the Wattpilot has received a new IP address or the password was changed in the app, the integration does not have to be removed.

Under Settings, Devices & services, click the three dots on the integration and choose **Reconfigure**. Address and password can be changed there. The previous address is already filled in.

The integration checks whether the same Wattpilot still answers at the new address. If it is a different device, the process is cancelled. This way entities and histories stay clearly assigned to one device. A second Wattpilot is added as a separate integration instead.

### Asking for the password again

If the Wattpilot rejects the stored password, the integration recognises this as a login error and not as a connection problem. Home Assistant then asks for the new password by itself. The address stays unchanged.

The setup also makes this distinction: a rejected password is reported as such, not as an unreachable device.

### Settings

With **Configure** on the integration you set whether only existing entities are created. See the section above.

## Updating the values

The values arrive by WebSocket push, so immediately with every change in the device. A fixed polling cycle is not needed.

In addition, a check every 60 seconds tests whether the connection is still up. If it breaks, it is re-established automatically, with increasing waiting times from 10 to at most 300 seconds.

## Behaviour at start-up

On first access the library `wattpilot-api` reads a description file from the disk. Home Assistant reports such access as an error if it briefly stops normal operation.

The integration therefore loads this file in a background thread and then keeps it in memory. It is loaded only once, even if several Wattpilots are set up.

One thing remains: with every login the library recalculates the password, which takes about 300 milliseconds. This happens inside the library and cannot be moved by the integration. It only occurs when connecting, not during normal operation, and Home Assistant does not report it as an error.

## Reloading the integration

If something changes in the configuration, the integration has to be reloaded. This happens in exactly one place, namely the update listener.

The dialogs themselves deliberately do not reload in addition. Since Home Assistant 2026.6 the combination of both is flagged because it would otherwise reload twice in a row. From version 2026.12 this would be an error.

## About the energy counters

The Wattpilot provides two total counters. **Energy Counter Total** is an extrapolated live value, **Energy Total Persisted** is the value actually stored, without this extrapolation.

The live value can therefore occasionally jump back by a few watt hours when the stored value catches up. All energy counters are therefore declared as **total** and not as strictly increasing. This is also what the API definition recommends.

It is suitable for the energy dashboard. If you prefer the smoother curve, you can enable **Energy Total Persisted** instead.

## Note on the power values

The power values per phase come from the measurement array `nrg` and are shown unchanged in watts. Please compare once with the display in the Wattpilot app. The library `wattpilot-api` scales these values by a factor of 0.001 for its own properties, which could indicate a different unit. The API definition gives no clear information on this.

## Important

The local Wattpilot protocol is not an official public Fronius interface. This project uses the open source implementation `wattpilot-api`.

The WebSocket access of the Wattpilot should not be reachable from the internet.

## Diagnostics

Under Settings, Devices & services the device has **Download diagnostics**. The file contains:

- all values reported by the Wattpilot including the individual values derived from them
- the complete chip list with names, counters and whether an ID is stored
- in which form the device reports the chips (`kartenformat`)
- the current transaction and the access control
- which entities were skipped because nothing was reported

Credentials and details that make the device findable on the network are replaced by a placeholder.

## Behaviour under load

The library reports every changed property individually. A full status message from the Wattpilot contains about 300 of them. If each were processed individually, every entity would write its state three hundred times for a single message.

The integration therefore collects the changes and processes them once at the end of the current pass. One message becomes exactly one update, without noticeable delay.

The complete contents of composite values, such as the chip list or the list of WiFi networks found, are in the attributes but are not written to the history database.

## Debugging

```yaml
logger:
  default: warning
  logs:
    custom_components.fronius_wattpilot_lutarym: debug
    wattpilot_api: debug
```

## License

GNU General Public License v3.0 (GPL-3.0), see LICENSE.
