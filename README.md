# CHANO ps2

Application Android TV en français, avec une version Android minimale fixée à **Android 10 (API 29)** et une cible de compilation Android 14 (API 34). Le projet est prévu pour Android 10 et versions ultérieures, sous réserve de compatibilité matérielle.

## Objectifs
- Interface Android TV en français et navigation à la télécommande.
- Détection des manettes USB et Bluetooth.
- Deux ports de commande indépendants, Joueur 1 et Joueur 2, pour les jeux compatibles multijoueur local.
- Contrôleur iPhone via le réseau Wi-Fi local.
- Profils graphiques Chano : Compatibilité, Équilibré, HD et Ultra HD.
- Fonctionnement hors ligne visé.

## Moteur PS2
Le dépôt référence le cœur open source **ARMSX2** (fork ARM64 de PCSX2, GPL-3.0) dans `external/armsx2`. Ametrine sert de référence pour sa construction Android.

Voir [la note d'intégration](docs/INTEGRATION_MOTEUR_PS2.md).

## État actuel
Le dépôt contient une base Android TV, une interface initiale, la détection des périphériques Gamepad/joystick et un workflow GitHub Actions qui construit un APK debug de cette base. **Le moteur PS2 n'est pas encore relié à l'application : cet APK n'est donc pas encore un émulateur PS2 jouable.** Les deux ports de manette, la liaison du BIOS au moteur PS2, le chargement des jeux et le rendu PS2 restent à intégrer et tester.

La compatibilité Android 10+ est configurée au niveau de l'application ; elle ne garantit pas que chaque téléviseur possède un processeur et un GPU assez puissants pour émuler la PS2.

## BIOS et jeux
Aucun BIOS Sony n'est stocké dans le dépôt public. Le projet sait copier automatiquement au premier démarrage un BIOS personnel pré-emballé dans `app/src/main/assets/bios/`, puis le conserver dans le stockage privé de l'application. Si l'asset privé n'est pas présent, l'import manuel depuis l'interface reste disponible. Les jeux restent à fournir par l'utilisateur.

## Préparer une compilation privée avec le BIOS personnel

Le fichier BIOS personnel ne doit **jamais** être ajouté au dépôt Git public. Pour fabriquer localement un APK qui l'inclut :

```bash
bash scripts/package-private-bios.sh "/chemin/SCPH-70004_BIOS_V12_PAL_200.BIN"
gradle :app:assembleDebug
```

Le script vérifie le nom et la taille attendue de 4 194 304 octets, puis place le fichier dans un dossier explicitement exclu par `.gitignore`. Au premier lancement, l'application le copie dans son dossier privé si aucun BIOS n'y existe déjà. Le workflow GitHub public ne reçoit ni ne publie ce fichier.

## Compilation
Le workflow GitHub Actions utilise Java 17 et Gradle 8.9 et publie l'APK debug comme artefact. Il ne compile pas encore le moteur natif ARMSX2.
