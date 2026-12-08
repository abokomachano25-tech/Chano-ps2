# Intégration du moteur PS2

## Base native

CHANO ps2 utilise l'application Android **Ametrine** comme intégration fonctionnelle du moteur **ARMSX2**, fork ARM64 de PCSX2. Le sous-module Ametrine se trouve dans `external/ametrine`; son sous-module ARMSX2 fournit le code C++ et les bibliothèques natives.

- Ametrine : https://github.com/kiraponz/Ametrine
- ARMSX2 : https://github.com/kiraponz/ARMSX2
- Licence : GPL-3.0 ou ultérieure.

Le workflow ne compile plus la petite interface de démonstration de l'ancien module CHANO. Il prépare les dépendances natives Ametrine/ARMSX2 puis compile son véritable module Android.

## Adaptations CHANO appliquées au build

Le script `scripts/patch-ametrine.py` applique les adaptations suivantes dans le sous-module, sans modifier ni republier son dépôt amont :

1. Nom visible **CHANO ps2** et identifiant Android `com.chano.ps2`.
2. `minSdk 29` conservé et `targetSdk 34` pour Android 14.
3. Traductions françaises des écrans essentiels de bibliothèque, BIOS et paramètres.
4. Aucun BIOS n'est intégré ni installé automatiquement : l'utilisateur l'importe manuellement depuis l'écran BIOS de l'émulateur.
5. Deux instances de traitement des manettes : première manette physique vers le port PS2 1, seconde vers le port PS2 2.

Le routage du second contrôleur est une adaptation de l'entrée Android. Il doit être validé avec deux modèles de manettes réels et avec un jeu qui prend effectivement en charge le multijoueur local. Une manette supplémentaire ne rend pas un jeu solo multijoueur.

## Compatibilité

- Minimum Android : 10 / API 29.
- Cible de l'application : API 34.
- SDK de compilation : API 37.0 (l'API de compilation n'augmente pas la version Android minimale ni la cible API 34).
- ABI native : `arm64-v8a`.
- NDK : `29.0.14206865`.
- CMake : `3.31.6`.
- La version amont indique une incompatibilité connue avec les appareils à pages mémoire de 16 Ko.

Android 14 / SDK 34 est la cible annoncée pour la télévision de test. Le fonctionnement réel dépend également du SoC, du GPU, des pilotes et de la mémoire disponible.

## Compilation

Le workflow `.github/workflows/android.yml` :
1. récupère les sous-modules récursivement ;
2. installe Java 25, Android SDK 37.0, NDK 29 et CMake 3.31.6 ;
3. applique `scripts/patch-ametrine.py` ;
4. exécute `external/ametrine/scripts/setup-armsx2.sh` ;
5. lance `./gradlew :app:assembleDebug` dans Ametrine ;
6. publie l'APK debug si la compilation réussit.

## BIOS manuel

Aucun BIOS Sony n'est stocké dans Git ni ajouté à l'APK public. L'utilisateur démarre l'application, ouvre l'écran BIOS de l'émulateur et choisit manuellement son propre fichier BIOS depuis le stockage de la TV. Le BIOS n'est ni copié depuis les assets ni sélectionné automatiquement par un script CHANO.

## Limites à ne pas confondre avec une fonction terminée

La compilation CI doit encore réussir et l'APK doit être installé et testé sur la télévision réelle. L'interface TV complète, la traduction intégrale, le contrôleur iPhone sur Wi-Fi et les profils Chano Graphics Enhancer ne sont pas encore livrés. Le moteur fournit ses réglages graphiques standards ; les profils Chano sont un travail distinct.
