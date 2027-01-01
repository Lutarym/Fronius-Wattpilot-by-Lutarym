# Fronius Wattpilot by Lutarym

[English](README.md) · [Deutsch](README.de.md) · **Français** · [日本語](README.ja.md)

Intégration Home Assistant pour la communication locale avec le Fronius Wattpilot.

Aucun compte Fronius ni connexion au cloud n’est nécessaire.

## Étendue

L’intégration connaît **254 entités**. Seules celles que votre appareil signale réellement sont créées.

### Actives par défaut

Seul ce qui sert au quotidien est actif. Huit entités fixes :

| Entité | Type | Signification |
|---|---|---|
| État du véhicule | Capteur | Aucun véhicule, En charge, Branché en attente, Charge terminée |
| Véhicule branché | Oui/Non | si une voiture est reliée au câble |
| Mode de charge | Sélection | Standard, Mode Eco, Mode Next Trip |
| Courant de charge | Nombre | 6 à 32 A |
| Puissance totale | Capteur | puissance de charge actuelle en W |
| Énergie totale | Capteur | index, adapté au tableau de bord Énergie |
| Énergie depuis le branchement | Capteur | énergie de la charge en cours |
| État d’erreur | Capteur | texte clair, par exemple surintensité ou surchauffe |

S’y ajoutent les entités des puces RFID : une par puce pour le compteur total, la dernière charge et la charge en cours, ainsi qu’une fois la carte active. Elles ne sont créées que si des puces sont enregistrées dans l’appareil. **Cartes RFID enregistrées** et **Transaction active** sont également actives par défaut. Détails dans la section sur les puces RFID.

Toutes les autres entités existent mais sont désactivées. Pour les activer : Paramètres, Appareils et services, Entités, chercher l’entité, cliquer dessus, roue dentée, activer.

### Disponibles mais désactivées

### Charge et commande

| Fonction | Type | Propriété |
|---|---|---|
| Courant de charge | Nombre, 6 à 32 A | `amp` |
| Limite de courant maximale | Nombre | `ama` |
| Courant de charge minimal | Nombre | `mca` |
| Mode de charge | Sélection : Default, Awattar, AutomaticStop | `lmo` |
| Forçage de la charge | Sélection : Neutral, Off, On | `frc` |
| Commutation de phase | Sélection : Auto, monophasé, triphasé | `psm` |
| Forcer monophasé | Interrupteur | `fsp` |
| Contrôle d’accès | Sélection : Open, Wait | `acs` |
| Verrouillage du câble | Sélection : Normal, AutoUnlock, AlwaysLock | `ust` |
| Limite d’énergie de charge | Nombre en Wh | `dwo` |
| État du véhicule | Capteur : Idle, Charging, WaitCar, Complete, Error | `car` |
| Raison de la charge | Capteur avec 25 états en texte clair | `modelStatus` |
| État d’erreur | Capteur en texte clair | `err` |
| Courant autorisé du véhicule | Capteur en A | `acu` |
| Charge autorisée | Capteur binaire | `alw` |

Le **forçage de la charge** permet de démarrer ou d’arrêter la charge immédiatement. `On` force la charge, `Off` l’empêche, `Neutral` laisse la décision au mode de charge réglé.

### Mesures

Tension, courant, puissance et facteur de puissance des trois phases et du neutre, ainsi que fréquence, capteurs de température, énergie totale, énergie totale enregistrée et énergie depuis le branchement.

### RFID et transpondeurs

| Fonction | Type | Propriété |
|---|---|---|
| Cartes enregistrées | Capteur, nombre avec liste dans les attributs, actif par défaut. Seulement sur les appareils qui signalent la liste `cards` | `cards` |
| Transaction active | Nombre, modifiable, actif par défaut | `trx` |
| Entités des puces | Par puce : énergie totale, énergie dernière charge et en charge | de `cards` ou de `c0n` à `c9n`, `c0e` à `c9e`, `c0i` à `c9i` |

Avec `trx`, une charge peut être autorisée sans présenter physiquement la carte. `0` signifie sans carte, `1` la première carte, `2` la deuxième, etc.

Les entités des cartes sont créées au démarrage selon les cartes réellement présentes. Après l’ajout ou la suppression d’une carte, l’intégration doit être rechargée.

### Surplus PV et onduleur

Charge sur surplus activée ou non, puissance de démarrage, hystérésis d’arrêt, seuil de passage en triphasé, hystérésis de phase, injection nulle avec décalage et limite de batterie.

L’onduleur Fronius fournit en plus la puissance PV, le soutirage réseau, la puissance et le niveau de charge de la batterie, ainsi que les moyennes correspondantes.

### Awattar et prix dynamiques

Pays, prix maximal, prix actuel du marché avec heures de début et de fin, liste complète des prix dans les attributs et indication de l’utilisation de prix dynamiques.

### Gestion de charge

Gestion activée ou non, type statique ou dynamique, courant total du groupe, identifiant du groupe, priorité, décalage de priorité, courant de repli et affectation des phases.

### Programmes horaires

Les programmes de charge pour les jours ouvrés, le samedi et le dimanche sont affichés avec leur mode de commande et les plages horaires complètes dans les attributs.

### Appareil et diagnostic

Firmware, numéro de série, modèle, nom affiché, force du signal Wi-Fi, heure, durée de fonctionnement, compteur de redémarrages et bouton de redémarrage.

## Modes de charge

Dans sa documentation, Fronius appelle les trois modes **Standard**, **Eco Mode** et **Next Trip Mode**. L’intégration reprend ces noms (en français « Standard », « Mode Eco » et « Mode Next Trip »).

La définition de l’API utilise des noms internes (Default, Awattar, AutomaticStop). Ils sont traduits ici vers les noms de l’application Fronius pour que l’affichage corresponde à ce que vous connaissez.

Pour démarrer ou arrêter immédiatement, quel que soit le mode, il existe aussi l’entité **Forçage de la charge**. Elle est désactivée par défaut.

## Puces RFID et association au véhicule

Si vous chargez plusieurs voitures, vous pouvez associer une puce NFC à chacune. Le Wattpilot tient alors un compteur d’énergie par puce, et l’intégration en fait des entités.

### Ce qui est créé

Trois entités sont créées par puce enregistrée. Le nom de la puce dans l’application Wattpilot figure dans leur nom, les valeurs sont donc directement associées au véhicule. Si la puce s’appelle « Zoe » dans l’application :

| Entité | Signification |
|---|---|
| Zoe énergie totale | Compteur de la puce sur toutes les charges, tenu par le Wattpilot |
| Zoe énergie dernière charge | Énergie de la charge en cours ou de la dernière avec cette puce |
| Zoe en charge | Oui, tant que cette puce détient la transaction et que du courant circule |

S’y ajoute une fois **Carte RFID active**. Elle montre le nom de la puce qui vient d’être présentée. Sans puce ou sans charge en cours, elle reste vide ; les détails sont alors dans les attributs.

Toutes ces entités sont actives immédiatement.

### Pour le tableau de bord Énergie

Utilisez **énergie totale** de chaque puce. C’est le compteur du Wattpilot lui-même, il continue sur toutes les charges.

**Énergie dernière charge** n’a volontairement pas de classe d’état et n’apparaît donc pas dans le tableau de bord Énergie. La valeur revient à zéro au début de chaque charge et ne convient pas comme index pour les statistiques à long terme.

### Deux formes de signalement des puces

Selon le firmware, le Wattpilot signale les puces de deux façons :

| Forme | Clé | Contenu |
|---|---|---|
| Liste | `cards` | une liste avec nom, énergie et identifiant par puce |
| Clés individuelles | `c0n` à `c9n`, `c0e` à `c9e`, `c0i` à `c9i` | Nom, énergie en Wh et présence d’un identifiant, avec une clé propre à chaque puce |

La liste des clés de l’API go-e v2 contient les clés individuelles à partir du firmware 60.0 et y indique `cards` comme supprimé. Depuis la version 2.9.0, l’intégration lit les deux formes. Jusqu’à 2.8.0, seule la liste était lue. Aucune entité de puce n’était donc créée pour un appareil à clés individuelles.

Sur les appareils à clés individuelles, le capteur **Cartes RFID enregistrées** n’existe pas, car l’appareil ne signale pas la liste. Les puces apparaissent alors directement comme entités.

### Comment fonctionne l’association

Le Wattpilot ne signale que deux choses : la liste des puces enregistrées et celle qui détient actuellement la transaction. Il n’existe pas de compteur par puce et par charge.

L’intégration retient donc elle-même l’énergie écoulée pendant qu’une puce détient la transaction. Après le débranchement, la valeur reste jusqu’à la prochaine charge avec la même puce. Elle est conservée lors des redémarrages de Home Assistant.

Si l’on charge sans puce, l’énergie n’est ajoutée à aucun compteur de puce. Il en va de même dans le Wattpilot.

### Si aucune entité de puce n’apparaît

À la connexion, le Wattpilot envoie son état en plusieurs messages partiels. La bibliothèque utilisée signale toutefois la connexion comme prête dès qu’un message de modification arrive, même si des messages partiels sont encore en route.

L’intégration attend donc que la liste des valeurs signalées ne change plus pendant plusieurs passages, vingt secondes au plus. Les valeurs tardives comme la liste des puces ne sont ainsi plus perdues.

Si le Wattpilot ne signale une valeur que plus tard, par exemple parce qu’une fonction vient d’être activée, elle est ensuite considérée comme présente en permanence.

S’il manque quand même des entités, le diagnostic aide : sous Paramètres, Appareils et services, choisissez **Télécharger les diagnostics** sur l’appareil. Le fichier montre les valeurs signalées, la liste des puces et les entités ignorées faute de signalement. Sous `rfid`, l’entrée `kartenformat` indique la forme de signalement des puces : `cards` pour la liste, `einzelschluessel` pour `c0n` et suivantes. Si elle est vide, l’appareil ne signale aucune puce.

### Enregistrer de nouvelles puces

Les puces s’enregistrent dans l’application Wattpilot, pas dans Home Assistant.

Il n’y a ensuite rien d’autre à faire : l’intégration remarque que la liste a changé et se recharge pour créer les entités de la nouvelle puce. Il en va de même quand une puce est renommée ou supprimée.

Renommer ne change que le nom affiché. L’identifiant unique suit la position de la puce dans l’appareil, l’historique est donc conservé.

### Autoriser sans puce

L’entité **Transaction active** peut aussi définir la transaction sans présenter de puce. Zéro signifie sans puce, un la première puce, deux la deuxième. Elle est active par défaut.

### Actives par défaut depuis 2.9.0

**Transaction active** et **Cartes RFID enregistrées** sont actives par défaut depuis la version 2.9.0. Si elles étaient encore désactivées d’une version antérieure, l’intégration les active au premier démarrage. Home Assistant recharge ensuite une fois l’intégration. Si vous avez désactivé vous-même l’une des deux, elle reste désactivée.

### Unité des compteurs de puces

La définition de l’API n’indique pas d’unité pour le compteur par puce. Pour les clés `c0e` à `c9e`, la liste des clés de l’API go-e v2 indique expressément Wh. La même unité est supposée pour la liste `cards`.

Merci de comparer une fois avec l’application Wattpilot. Si cela ne correspond pas, `CARD_ENERGY_UNIT` dans `const.py` est l’endroit à modifier.

## Ce que le Wattpilot ne fournit pas

Le Wattpilot ne lit **aucune donnée du véhicule**. Il n’y a ni niveau de charge ni autonomie de la voiture.

Les champs type de véhicule (`ct`) et consommation (`cco`) sont des textes libres que vous saisissez vous-même. Selon la définition de l’API, ils ne sont enregistrés que pour l’application.

La valeur `fbuf_akkuSOC` est le niveau de charge de la **batterie domestique PV** reliée à l’onduleur Fronius, pas celui du véhicule.

Du véhicule, seuls sont disponibles l’état de connexion (`car`), le courant que le véhicule peut tirer (`acu`) et l’intensité admissible du câble (`cbl`).

## Service : définir un paramètre

Pour les paramètres sans entité propre, il existe le service `fronius_wattpilot_lutarym.set_property`.

```yaml
action: fronius_wattpilot_lutarym.set_property
data:
  device_id: <votre Wattpilot>
  property: amp
  value: 16
```

## Seulement les entités existantes

À la connexion, l’intégration vérifie quelles valeurs votre Wattpilot signale réellement. Des entités ne sont créées que pour celles-ci.

C’est utile, car tous les appareils ne fournissent pas toutes les valeurs. Sans onduleur Fronius, pas de valeurs PV ; sans gestion de charge, pas de valeurs de groupe ; et selon le firmware, certaines données manquent complètement.

La liste des entités se limite ainsi à ce qui existe vraiment chez vous.

### Déroulement de la vérification

Le Wattpilot signale parfois son état en plusieurs messages partiels. Après la connexion, l’intégration attend donc qu’aucune nouvelle valeur n’arrive, huit secondes au plus. Ce n’est qu’ensuite que sont choisies les entités à créer.

Pour les valeurs composées, on vérifie aussi que chaque valeur existe vraiment. Si votre appareil ne signale que les trois tensions dans le tableau des mesures, seules ces trois entités sont créées, et pas les treize autres.

Les valeurs signalées mais actuellement vides sont considérées comme présentes. La transaction active, par exemple, est vide tant qu’aucune carte n’est utilisée. L’entité est créée quand même.

Si, contre toute attente, l’appareil ne signale rien, toutes les entités sont créées par précaution et un avertissement est inscrit dans le journal.

### Désactiver

Sous Paramètres, Appareils et services, **Configurer** sur l’intégration permet de désactiver la vérification. Les 254 entités possibles sont alors de nouveau créées.

Après le changement, l’intégration se recharge automatiquement.

### Nettoyage des anciennes entités

Home Assistant ne supprime pas de lui-même les entités qu’une intégration ne crée plus. Elles restent dans la liste comme **Indisponible**.

L’intégration supprime automatiquement ces restes au démarrage. Deux cas sont concernés : les entités de versions antérieures et les valeurs que votre appareil ne fournit pas.

Par prudence, rien n’est supprimé si la vérification est désactivée, si l’appareil n’a rien signalé à la connexion ou si aucune entité n’a été créée. Une coupure isolée à la connexion ne doit pas détruire l’historique d’une entité.

Ce qui a été supprimé figure dans le journal.

### Pourquoi certaines valeurs manquent

Toutes les valeurs n’existent pas sur tous les appareils. Trois exemples que la définition de l’API indique comme propres à un appareil : l’écart de courant, l’écart de puissance et l’âge des données de l’onduleur n’existent que sur une autre variante, pas sur le Fronius Wattpilot.

Les valeurs signalées par votre appareil figurent dans le journal quand le débogage est activé.

## Langues

L’intégration est entièrement traduite en **allemand, anglais, français et japonais**.

Sont traduits les 254 noms d’entités, les valeurs des listes et des capteurs d’état, la boîte de configuration et la description du service.

La langue suit le réglage de votre compte utilisateur Home Assistant. Elle se change dans le profil utilisateur, en bas à gauche.

Les identifiants purement techniques ne sont pas traduits, comme les raisons de redémarrage du microcontrôleur ou les modes flash. Ils ne concernent que des entités de diagnostic, désactivées par défaut.

Les traductions se trouvent dans `custom_components/fronius_wattpilot_lutarym/translations/` et peuvent y être adaptées.

## Installation

### HACS

Ajouter ce dépôt GitHub comme dépôt personnalisé de catégorie `Integration` et l’installer.

### Manuelle

Copier le dossier `custom_components/fronius_wattpilot_lutarym` vers `/config/custom_components/`.

Redémarrer ensuite Home Assistant et ajouter l’intégration **Fronius Wattpilot by Lutarym** sous Paramètres, Appareils et services.

## Configuration

Seuls l’adresse IP locale et le mot de passe du Wattpilot sont nécessaires. C’est le mot de passe défini dans l’application Wattpilot.

### Modifier la connexion plus tard

Si le Wattpilot a reçu une nouvelle adresse IP ou si le mot de passe a été modifié dans l’application, l’intégration n’a pas besoin d’être supprimée.

Sous Paramètres, Appareils et services, cliquez sur les trois points de l’intégration et choisissez **Reconfigurer**. L’adresse et le mot de passe s’y modifient. L’ancienne adresse est déjà remplie.

L’intégration vérifie que le même Wattpilot répond à la nouvelle adresse. S’il s’agit d’un autre appareil, l’opération est annulée. Les entités et historiques restent ainsi clairement associés à un appareil. Un second Wattpilot s’ajoute comme intégration distincte.

### Nouvelle demande du mot de passe

Si le Wattpilot refuse le mot de passe enregistré, l’intégration le reconnaît comme une erreur d’identification et non de connexion. Home Assistant demande alors de lui-même le nouveau mot de passe. L’adresse reste inchangée.

La configuration fait la même distinction : un mot de passe refusé est signalé comme tel, et non comme un appareil injoignable.

### Réglages

**Configurer** sur l’intégration permet de choisir si seules les entités existantes sont créées. Voir la section plus haut.

## Mise à jour des valeurs

Les valeurs arrivent par WebSocket en mode push, donc immédiatement à chaque changement dans l’appareil. Aucun cycle d’interrogation fixe n’est nécessaire.

De plus, une vérification toutes les 60 secondes contrôle que la connexion tient. Si elle est coupée, elle est rétablie automatiquement, avec une attente croissante de 10 à 300 secondes au plus.

## Comportement au démarrage

Au premier accès, la bibliothèque `wattpilot-api` lit un fichier de description sur le disque. Home Assistant signale ces accès comme erreur s’ils interrompent brièvement le fonctionnement.

L’intégration charge donc ce fichier dans un thread d’arrière-plan et le garde ensuite en mémoire. Il n’est chargé qu’une fois, même avec plusieurs Wattpilot.

Un point demeure : à chaque connexion, la bibliothèque recalcule le mot de passe, ce qui prend environ 300 millisecondes. Cela se passe dans la bibliothèque et ne peut pas être déplacé par l’intégration. Cela n’arrive qu’à l’établissement de la connexion, et Home Assistant ne le signale pas comme erreur.

## Rechargement de l’intégration

Si la configuration change, l’intégration doit être rechargée. Cela se fait à un seul endroit, l’update listener.

Les boîtes de dialogue ne rechargent volontairement pas en plus. Depuis Home Assistant 2026.6, la combinaison des deux est signalée, car elle rechargerait deux fois de suite. À partir de la version 2026.12, ce serait une erreur.

## À propos des compteurs d’énergie

Le Wattpilot fournit deux compteurs totaux. **Énergie totale** est une valeur extrapolée en direct, **Énergie totale enregistrée** la valeur réellement enregistrée, sans extrapolation.

La valeur en direct peut donc parfois reculer de quelques wattheures quand la valeur enregistrée la rattrape. Tous les compteurs sont pour cela déclarés comme **total** et non comme strictement croissants. C’est aussi ce que recommande la définition de l’API.

Cela convient au tableau de bord Énergie. Pour une courbe plus régulière, activez plutôt **Énergie totale enregistrée**.

## Remarque sur les valeurs de puissance

Les puissances par phase proviennent du tableau de mesures `nrg` et sont affichées telles quelles en watts. Merci de comparer une fois avec l’application Wattpilot. La bibliothèque `wattpilot-api` multiplie ces valeurs par 0,001 pour ses propres propriétés, ce qui pourrait indiquer une autre unité. La définition de l’API n’est pas claire à ce sujet.

## Important

Le protocole local du Wattpilot n’est pas une interface publique officielle de Fronius. Ce projet utilise l’implémentation open source `wattpilot-api`.

L’accès WebSocket du Wattpilot ne doit pas être joignable depuis internet.

## Diagnostic

Sous Paramètres, Appareils et services, l’appareil propose **Télécharger les diagnostics**. Le fichier contient :

- toutes les valeurs signalées par le Wattpilot et les valeurs individuelles qui en sont tirées
- la liste complète des puces avec noms, compteurs et présence d’un identifiant
- la forme sous laquelle l’appareil signale les puces (`kartenformat`)
- la transaction en cours et le contrôle d’accès
- les entités ignorées faute de signalement

Les identifiants et les données permettant de trouver l’appareil sur le réseau y sont remplacés par un texte neutre.

## Comportement sous charge

La bibliothèque signale chaque propriété modifiée séparément. Un message d’état complet du Wattpilot en contient environ 300. Si chacune était traitée séparément, chaque entité réécrirait son état trois cents fois pour un seul message.

L’intégration regroupe donc les modifications et les traite une fois à la fin du passage en cours. Un message devient exactement une mise à jour, sans retard sensible.

Le contenu complet des valeurs composées, comme la liste des puces ou des réseaux Wi-Fi trouvés, figure dans les attributs, mais n’est pas écrit dans la base d’historique.

## Recherche d’erreurs

```yaml
logger:
  default: warning
  logs:
    custom_components.fronius_wattpilot_lutarym: debug
    wattpilot_api: debug
```

## Licence

GNU General Public License v3.0 (GPL-3.0), voir LICENSE.
