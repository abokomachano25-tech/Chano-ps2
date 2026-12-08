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
- Patch CHANO pour le nom de l'application, les premières traductions françaises et le ciblage Android 14.
- Routage prévu des deux premières manettes physiques vers les ports PS2 1 et 2. Le multijoueur dépend du jeu PS2 et doit être testé avec deux manettes sur le téléviseur.
- Interface française partielle : les écrans principaux de bibliothèque, BIOS et paramètres sont traduits ; des écrans avancés peuvent encore afficher des textes anglais.

## BIOS et jeux

Aucun BIOS Sony ni jeu commercial n'est distribué dans le dépôt public. Utilise uniquement un BIOS extrait d'une console que tu es autorisé à utiliser et tes propres copies de jeux.

Le script de patch installe automatiquement le BIOS personnel s'il a été placé dans les assets privés avant la compilation. Au premier scan de la bibliothèque, l'application le copie dans son dossier privé et le sélectionne. Sans asset privé, l'import manuel reste disponible.

Pour préparer une compilation privée avec ton BIOS :

```bash
git clone --recurse-submodules https://github.com/abokomachano25-tech/Chano-ps2.git
cd Chano-ps2
bash scripts/package-private-bios.sh "/chemin/SCPH-70004_BIOS_V12_PAL_200.BIN"
python3 scripts/patch-ametrine.py external/ametrine
bash external/ametrine/scripts/setup-armsx2.sh
cd external/ametrine
./gradlew :app:assembleDebug
```

Le fichier BIOS est exclu de Git par `.gitignore`. Ne le pousse jamais sur GitHub.

## Compilation de test GitHub

Le workflow GitHub Actions :
1. récupère les sous-modules Ametrine et ARMSX2 ;
2. installe Java 25, Android SDK 37.0, NDK 29 et CMake 3.31.6 ;
3. applique le patch CHANO ;
4. prépare les dépendances natives et compile l'APK debug.

L'APK n'est publiable comme artefact qu'après réussite de toutes ces étapes. Le BIOS personnel n'est pas inclus dans la compilation publique.

## Fonctions encore à terminer / vérifier

Le moteur natif et le lancement réel des jeux doivent être validés sur la TV cible. L'affectation de deux manettes doit être testée avec des contrôleurs réels. Le contrôleur iPhone via Wi-Fi, une interface Android TV entièrement optimisée, les profils Chano Graphics Enhancer et la traduction complète restent des développements séparés.

## Licences

Ametrine et ARMSX2/PCSX2 sont sous GPL-3.0 ou ultérieure. Les notices et licences des dépendances doivent être conservées et les sources correspondantes fournies lors de toute redistribution d'un APK dérivé. CHANO ps2 n'est pas affilié à Sony, PCSX2 ou ARMSX2.
