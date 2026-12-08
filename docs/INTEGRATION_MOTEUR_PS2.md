# Intégration du moteur PS2

## Moteur retenu

CHANO ps2 référence le cœur **ARMSX2**, fork ARM64 de PCSX2, sous licence GPL-3.0. Le projet Android Ametrine documente une intégration Android concrète avec ce cœur.

- Source du cœur : https://github.com/kiraponz/ARMSX2
- Branche épinglée : `ametrine`
- Révision épinglée : `6d9d8467be5aa42775de7fdf76ad947cf3fce293`
- Exemple Android : https://github.com/kiraponz/Ametrine

## Compatibilité Android

- Version minimale demandée pour CHANO ps2 : **Android 10 (API 29)**.
- Cible de compilation : Android 14 (API 34), correspondant au SDK de la télévision de test, compatible avec les versions Android 10 et ultérieures dans la limite des capacités du matériel.
- La télévision de développement annoncée par l'utilisateur fonctionne sous Android 14.
- Le moteur Android de référence Ametrine indique une cible matérielle `arm64-v8a` et une limite connue concernant les appareils à pages mémoire de 16 Ko. Cette contrainte doit être vérifiée sur le téléviseur réel ; Android 10+ ne garantit pas à lui seul la compatibilité du moteur.
- Les performances PS2 dépendent fortement du processeur, du GPU, de la mémoire et des pilotes graphiques du téléviseur.

## Construction actuelle

Le workflow GitHub Actions construit l'application Android de base avec Gradle 8.9 et Java 17 et publie un APK debug. Il ne compile pas encore le cœur PS2 natif.

## Étapes restantes avant une vraie intégration

1. Initialiser le sous-module et récupérer les dépendances natives.
2. Construire les bibliothèques natives ARM64 avec NDK/CMake.
3. Créer la couche JNI Kotlin/C++ pour ouvrir un jeu, afficher la surface vidéo et transmettre les événements d'entrée.
4. Relier séparément les manettes des joueurs 1 et 2 aux ports du moteur.
5. Ajouter l'import du BIOS depuis un fichier choisi par l'utilisateur ; aucun BIOS Sony n'est distribué.
6. Ajouter la bibliothèque de jeux et tester plusieurs titres sur Android TV 10, 11, 12, 13 et 14+.

**État honnête :** le code source du cœur est référencé comme sous-module Git, mais la couche JNI, le chargement des jeux et l'exécution effective ne sont pas terminés. L'APK de base n'est pas encore un émulateur PS2 jouable.

## BIOS, jeux et licence

Le BIOS doit être fourni par l'utilisateur à partir d'une console qu'il possède. Aucun BIOS Sony ni jeu commercial n'est inclus. Les jeux doivent être des copies que l'utilisateur est autorisé à utiliser.

ARMSX2/PCSX2 et le port Android de référence sont sous GPL-3.0. Toute distribution d'un binaire dérivé devra respecter cette licence, fournir les sources correspondantes et conserver les avis de licence. Les licences des dépendances tierces doivent aussi être respectées.
