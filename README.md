# CHANO ps2

**CHANO ps2** est une application Android basée sur le véritable moteur d'émulation PS2 **ARMSX2** (fork ARM64 de PCSX2) et son intégration Android Ametrine.

## Compatibilité visée

- Android 10 minimum (API 29).
- Cible Android 14 (API 34).
- Compilation avec Android SDK 37.0 (plateforme installée sous `android-37.0`), NDK 29 et CMake 3.31.6, requis par la version actuelle du moteur.
- ABI native : `arm64-v8a`. Les téléviseurs 32 bits ne sont pas pris en charge par ce moteur.
- Le matériel doit disposer d'un processeur et d'un GPU suffisamment puissants. Les appareils utilisant des pages mémoire de 16 Ko ne sont pas pris en charge par la version amont actuelle.

La compatibilité Android 10+ ne garantit donc pas que chaque téléviseur puisse émuler correctement tous les jeux PS2.

## Moteur et fonctions

- Moteur PS2 natif ARMSX2/PCSX2, compilé avec l'application Android Ametrine.
- Bibliothèque de jeux, BIOS, paramètres graphiques et audio, sauvegardes et états rapides fournis par la base Ametrine.
- Marque CHANO, bannière de lancement Android TV et catégorie Leanback pour les télécommandes.
- Traductions françaises étendues pour la bibliothèque, le BIOS et plusieurs catégories/options des paramètres ; quelques écrans avancés peuvent rester en anglais.
- Routage logiciel des deux premières manettes physiques vers les ports PS2 1 et 2. La compilation confirme le code, mais le fonctionnement de deux contrôleurs doit encore être testé sur le téléviseur avec un jeu multijoueur compatible.
- Manette iPhone expérimentale via le navigateur Safari : pendant une partie, l'application affiche une adresse locale protégée par un jeton. L'iPhone et la TV doivent être sur le même Wi-Fi ; la page pilote le port PS2 2 sans cloud. Fonction à valider en conditions réelles.
- Interface française partielle : les écrans principaux de bibliothèque, BIOS et paramètres sont traduits ; des écrans avancés peuvent encore afficher des textes anglais.

## BIOS et jeux

Aucun BIOS Sony ni jeu commercial n'est distribué dans le dépôt public. Utilise uniquement un BIOS extrait d'une console que tu es autorisé à utiliser et tes propres copies de jeux.

Le BIOS n'est jamais intégré à l'APK, copié automatiquement ou sélectionné par le script de compilation. Au premier lancement, ouvre les paramètres BIOS de l'émulateur et importe manuellement un fichier BIOS extrait de ta propre console. Le fichier reste dans le stockage privé de l'application.

## Compilation de test GitHub

Le workflow GitHub Actions :
1. récupère les sous-modules Ametrine et ARMSX2 ;
2. installe Java 25, Android SDK 37.0, NDK 29 et CMake 3.31.6 ;
3. applique le patch CHANO ;
4. prépare les dépendances natives et compile l'APK debug.

L'APK n'est publiable comme artefact qu'après réussite de toutes ces étapes. Le BIOS personnel n'est pas inclus dans la compilation publique.

## Fonctions encore à terminer / vérifier

Le moteur natif et le lancement réel des jeux doivent être validés sur la TV cible. L'affectation de deux manettes doit être testée avec des contrôleurs réels. Le contrôleur iPhone via Wi-Fi est maintenant intégré en version expérimentale ; l'accès réseau local, l'affichage de l'adresse et les commandes doivent être testés sur la TV et l'iPhone. L'interface Leanback et la bannière TV sont ajoutées, mais la navigation complète à la télécommande doit être validée sur le téléviseur. Les profils graphiques s'appuient pour l'instant sur les réglages et préréglages natifs d'Ametrine ; aucun profil CHANO autonome n'est encore ajouté.

## Licences

Ametrine et ARMSX2/PCSX2 sont sous GPL-3.0 ou ultérieure. Les notices et licences des dépendances doivent être conservées et les sources correspondantes fournies lors de toute redistribution d'un APK dérivé. CHANO ps2 n'est pas affilié à Sony, PCSX2 ou ARMSX2.
