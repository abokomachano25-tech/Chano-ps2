# CHANO ps2

Projet Android TV en français pour une application d'émulation PlayStation 2.

## Fonctions prévues
- Interface Android TV en français.
- Détection des manettes USB et Bluetooth.
- Deux ports de commande : Joueur 1 et Joueur 2, pour les jeux compatibles multijoueur local.
- Contrôleur iPhone via Wi-Fi local.
- Chano Graphics Enhancer : profils Compatibilité, Équilibré, HD et Ultra HD.
- Fonctionnement hors ligne visé.

## Moteur PS2
Le dépôt référence le cœur open source **ARMSX2** (fork ARM64 de PCSX2, GPL-3.0) dans `external/armsx2`. Le projet Android Ametrine sert de référence technique pour sa construction Android.

Voir [la note d'intégration](docs/INTEGRATION_MOTEUR_PS2.md) pour les exigences, licences et étapes natives restantes.

## État actuel
Le dépôt contient une base Android TV, une interface initiale, la détection des périphériques Gamepad/joystick et un workflow de compilation de l'application de base. Le cœur PS2 est référencé en sous-module, mais la couche JNI et le raccordement vidéo/commandes ne sont pas terminés. **Il ne s'agit pas encore d'un émulateur PS2 jouable.**

## BIOS et jeux
Aucun BIOS Sony ni jeu commercial n'est fourni. L'utilisateur doit importer un BIOS et des copies de jeux qu'il est légalement autorisé à utiliser. Un BIOS fourni par l'utilisateur ne sera intégré à une distribution que si les droits permettent sa redistribution.

## Compilation
Le workflow GitHub Actions construit actuellement la base Android. La compilation du cœur natif ARM64 nécessite les dépendances et versions NDK/CMake indiquées dans la note d'intégration.
