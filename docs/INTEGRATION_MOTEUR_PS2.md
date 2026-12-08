# Intégration du moteur PS2

## Moteur retenu pour étude et intégration

CHANO ps2 référence le cœur **ARMSX2**, fork ARM64 de PCSX2, sous licence GPL-3.0. Le dépôt amont maintient un port Android ; le projet Ametrine documente une intégration Android concrète avec ce cœur.

- Source du cœur : https://github.com/kiraponz/ARMSX2
- Branche épinglée pour cette intégration : `ametrine`
- Révision épinglée : `6d9d8467be5aa42775de7fdf76ad947cf3fce293`
- Exemple Android de référence : https://github.com/kiraponz/Ametrine

## Contraintes techniques constatées

L'exemple Android Ametrine demande Android 10 ou plus, ABI `arm64-v8a`, Android NDK 29.0.14206865, CMake 3.31.6, Python 3 et Git. Il signale aussi une limite avec les appareils utilisant des pages mémoire de 16 Ko.

Ces contraintes doivent être testées sur les télévisions cibles avant de promettre la compatibilité. Certaines Android TV sont en architecture différente ou trop peu puissantes pour l'émulation PS2.

## Étapes restantes avant une vraie intégration

1. Initialiser le sous-module et récupérer les dépendances natives.
2. Construire les bibliothèques natives ARM64 avec NDK/CMake.
3. Créer la couche JNI Kotlin/C++ pour ouvrir un jeu, afficher la surface vidéo et transmettre les événements d'entrée.
4. Relier les deux ports de manette aux ports 1 et 2 du cœur.
5. Ajouter l'import du BIOS depuis un fichier choisi par l'utilisateur ; aucun BIOS Sony n'est distribué dans ce dépôt.
6. Tester plusieurs jeux et plusieurs modèles Android TV.

**État :** le code source du cœur est référencé comme sous-module Git. La couche JNI, le chargement des jeux et l'exécution effective ne sont pas encore terminés. Le projet ne doit pas être présenté comme un émulateur jouable avant ces étapes et des tests sur appareil.

## Licence

ARMSX2/PCSX2 et le port Android de référence sont sous GPL-3.0. Toute distribution d'un binaire dérivé devra respecter la GPL-3.0, fournir les sources correspondantes et conserver les avis de licence. Les licences des dépendances tierces doivent aussi être respectées.
