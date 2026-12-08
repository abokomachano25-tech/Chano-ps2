# CHANO ps2

Application Android TV en français, destinée à accueillir un moteur d'émulation PlayStation 2.

## Fonctions prévues
- Interface Android TV en français.
- Détection des manettes USB et Bluetooth.
- Deux ports de manette : Joueur 1 et Joueur 2, pour les jeux prenant en charge le multijoueur local.
- Contrôleur iPhone via réseau Wi-Fi local (à développer).
- Chano Graphics Enhancer : profils Compatibilité, Équilibré, HD et Ultra HD (à développer).
- Fonctionnement hors ligne visé.

## État actuel
Cette première base contient l'application Android, l'écran d'accueil, la détection initiale des périphériques Gamepad/joystick et un workflow GitHub Actions pour produire un APK de test.

**Le moteur PS2 n'est pas encore intégré.** Cette version n'est donc pas encore un émulateur PS2 fonctionnel.

## BIOS et jeux
Aucun BIOS Sony ni jeu commercial n'est fourni dans ce dépôt. L'utilisateur doit importer un BIOS et des copies de jeux qu'il est légalement autorisé à utiliser. Le BIOS fourni par l'utilisateur ne sera intégré à une distribution que si ses droits permettent cette redistribution.

## Compilation
Le workflow GitHub Actions se lance à chaque push sur main ou manuellement depuis l'onglet Actions. L'APK de test est publié comme artefact CHANO-ps2-debug.
