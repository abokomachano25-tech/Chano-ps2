#!/usr/bin/env python3
"""Apply CHANO branding, French core strings and two-controller input to Ametrine."""
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

root = Path(sys.argv[1] if len(sys.argv) > 1 else "external/ametrine")
if not (root / "app/build.gradle.kts").is_file():
    raise SystemExit("Ametrine source not found: run git submodule update --init --recursive")

def replace_once(path: Path, old: str, new: str) -> None:
    data = path.read_text(encoding="utf-8")
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one match in {path}: {old[:90]!r}; found {count}")
    path.write_text(data.replace(old, new), encoding="utf-8")

def replace_text_once(data: str, old: str, new: str) -> str:
    count = data.count(old)
    if count != 1:
        raise SystemExit(f"Expected exactly one source match: {old[:90]!r}; found {count}")
    return data.replace(old, new)

# CHANO package identity. Keep the upstream Kotlin namespace so the native JNI class names stay intact.
gradle = root / "app/build.gradle.kts"
data = gradle.read_text(encoding="utf-8")
data, n1 = re.subn(r'applicationId = "com\.kira3\.ametrine"', 'applicationId = "com.chano.ps2"', data, count=1)
data, n2 = re.subn(r'targetSdk = 37', 'targetSdk = 34', data, count=1)
if n1 != 1 or n2 != 1:
    raise SystemExit("Could not set CHANO applicationId / Android 14 targetSdk in Ametrine Gradle file")
gradle.write_text(data, encoding="utf-8")

# Ametrine already declares compileSdk 37 for current AndroidX dependencies.
# Validate it without changing targetSdk: Android 14 remains target API 34.
for module_gradle in (root / "app/build.gradle.kts", root / "emucore/build.gradle.kts"):
    module_data = module_gradle.read_text(encoding="utf-8")
    if module_data.count("version = release(37)") != 1:
        raise SystemExit(f"Expected compile SDK 37 in {module_gradle}")

# Make the app visible and navigable from Android TV launchers and remotes.
manifest = root / "app/src/main/AndroidManifest.xml"
replace_once(manifest,
    '<manifest xmlns:android="http://schemas.android.com/apk/res/android">',
    '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n'
    '    <uses-feature android:name="android.software.leanback" android:required="false" />\n'
    '    <uses-feature android:name="android.hardware.gamepad" android:required="false" />\n'
    '    <uses-feature android:name="android.hardware.usb.host" android:required="false" />\n'
    '    <uses-feature android:name="android.hardware.touchscreen" android:required="false" />')
replace_once(manifest,
    '<category android:name="android.intent.category.LAUNCHER" />',
    '<category android:name="android.intent.category.LAUNCHER" />\n                <category android:name="android.intent.category.LEANBACK_LAUNCHER" />')

# Scalable banner for Android TV launchers.
replace_once(manifest, 'android:name=".MainActivity"', 'android:banner="@drawable/chano_tv_banner"\n            android:name=".MainActivity"')
banner = root / "app/src/main/res/drawable/chano_tv_banner.xml"
banner.parent.mkdir(parents=True, exist_ok=True)
# Validate generated Android XML before Gradle starts.
ET.parse(manifest)
ET.parse(banner)

banner.write_text('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="320dp" android:height="180dp" android:viewportWidth="320" android:viewportHeight="180">
    <path android:fillColor="#101522" android:pathData="M0,0h320v180h-320z"/>
    <path android:fillColor="#35D0BA" android:pathData="M38,67h62c13,0 22,8 25,21l7,27c2,9 -8,16 -16,10l-21,-16h-52l-21,16c-8,6 -18,-1 -16,-10l7,-27c3,-13 12,-21 25,-21z"/>
    <path android:fillColor="#101522" android:pathData="M55,79h10v30h-10zM45,89h30v10h-30z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M158,65h8v50h-8zM174,65h8v50h-8zM190,65h8v50h-8zM206,65h8v50h-8z"/>
</vector>
''', encoding="utf-8")

strings = root / "app/src/main/res/values/strings.xml"
replace_once(strings, '<string name="app_name">Ametrine</string>', '<string name="app_name">CHANO ps2</string>')

# BIOS is deliberately not bundled or auto-installed. Users import their own BIOS
# through the emulator's existing BIOS screen / file picker.

# Separate physical controllers are assigned to the two independent PS2 ports.
activity = root / "app/src/main/java/com/kira3/ametrine/emulation/EmulationActivity.kt"
data = activity.read_text(encoding="utf-8")
data = replace_text_once(data,
    '    private val gamepad by lazy { GamepadInput(core) }',
    '    private val gamepad by lazy { GamepadInput(core, port = 0) }\n    private val gamepad2 by lazy { GamepadInput(core, port = 1) }')
data = replace_text_once(data,
    '        gamepad.onControllerUsed = { touchPadVisible = false }',
    '        gamepad.onControllerUsed = { touchPadVisible = false }\n        gamepad2.onControllerUsed = { touchPadVisible = false }')
data = replace_text_once(data,
    '        settings?.let { gamepad.configure(it.controls) }',
    '        settings?.let {\n            gamepad.configure(it.controls)\n            gamepad2.configure(it.controls)\n        }')
data, release_count = re.subn(
    r'(?m)^(\s*)gamepad\.releaseAll\(\)$',
    lambda m: m.group(0) + "\n" + m.group(1) + "gamepad2.releaseAll()",
    data
)
if release_count < 1:
    raise SystemExit("No controller release points found")
data = replace_text_once(data,
    '        return gamepad.onKeyEvent(event) || super.dispatchKeyEvent(event)',
    '        return gamepadForDevice(event.deviceId).onKeyEvent(event) || super.dispatchKeyEvent(event)')
data = replace_text_once(data,
    '        return gamepad.onMotionEvent(event) || super.dispatchGenericMotionEvent(event)',
    '        return gamepadForDevice(event.deviceId).onMotionEvent(event) || super.dispatchGenericMotionEvent(event)')
menu_marker = '    private fun menuKeyEvent(event: KeyEvent): KeyEvent {'
helper = '''    /** First connected physical pad drives PS2 port 1; the second drives port 2. */
    private fun gamepadForDevice(deviceId: Int): GamepadInput {
        val ids = InputDevice.getDeviceIds().filter { id ->
            val device = InputDevice.getDevice(id) ?: return@filter false
            val sources = device.sources
            (sources and InputDevice.SOURCE_GAMEPAD) == InputDevice.SOURCE_GAMEPAD ||
                (sources and InputDevice.SOURCE_JOYSTICK) == InputDevice.SOURCE_JOYSTICK
        }
        return if (ids.indexOf(deviceId) > 0) gamepad2 else gamepad
    }

'''
if data.count(menu_marker) != 1:
    raise SystemExit("Could not locate controller routing insertion point")
data = data.replace(menu_marker, helper + menu_marker)
activity.write_text(data, encoding="utf-8")

# French translations for the primary library, BIOS and settings screens.
fr = root / "app/src/main/res/values-fr/strings.xml"
fr.parent.mkdir(parents=True, exist_ok=True)
fr.write_text('''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">CHANO ps2</string>
    <string name="navigate_back">Retour</string>
    <string name="library_title">Bibliothèque</string>
    <string name="library_empty">Aucun jeu trouvé dans ce dossier</string>
    <string name="library_no_folder">Sélectionne le dossier de tes jeux</string>
    <string name="library_select_game_folder">Choisir le dossier des jeux</string>
    <string name="library_boot_bios">Démarrer le BIOS</string>
    <string name="library_change_game_folder">Changer le dossier des jeux</string>
    <string name="library_more">Plus d’options</string>
    <string name="library_bios_missing">Aucun BIOS sélectionné</string>
    <string name="library_bios_missing_summary">Un BIOS PS2 est nécessaire pour démarrer les jeux</string>
    <string name="library_bios_set_up">Configurer</string>
    <string name="library_message_scan_failed">Impossible de lire le dossier des jeux</string>
    <string name="library_message_bios_required">Sélectionne d’abord un BIOS</string>
    <string name="library_message_core_unavailable">L’émulateur n’est pas compatible avec cet appareil</string>
    <string name="bios_title">BIOS</string>
    <string name="bios_empty">Aucun BIOS ajouté</string>
    <string name="bios_add">Ajouter un BIOS</string>
    <string name="bios_adding">Ajout en cours…</string>
    <string name="bios_invalid">Ce fichier n’est pas un BIOS PS2 valide</string>
    <string name="bios_delete">Supprimer</string>
    <string name="bios_about">Ajoute une copie du BIOS provenant de ta propre PS2.</string>
    <string name="settings_title">Paramètres</string>
    <string name="settings_graphics">Graphismes</string>
    <string name="settings_graphics_summary">Moteur graphique, résolution et affichage</string>
    <string name="settings_performance">Performances</string>
    <string name="settings_performance_summary">Profils, vitesse et processeur</string>
    <string name="settings_audio">Audio</string>
    <string name="settings_audio_summary">Volume et latence</string>
    <string name="settings_controls">Commandes</string>
    <string name="settings_controls_summary">Manettes et commandes tactiles</string>
    <string name="settings_ok">OK</string>
    <string name="settings_cancel">Annuler</string>
</resources>
''', encoding="utf-8")

# Add further French strings without duplicating identifiers already translated above.
translations = {
    'library_search': 'Rechercher', 'library_search_close': 'Fermer la recherche',
    'library_search_hint': 'Titre ou numéro de série', 'library_no_matches': 'Aucun jeu correspondant',
    'library_sort': 'Trier', 'library_sort_recently_played': 'Récemment joués',
    'library_sort_title': 'Titre', 'library_sort_play_time': 'Temps de jeu',
    'library_sort_recently_added': 'Ajoutés récemment', 'library_sort_size': 'Taille',
    'library_favorite': 'Ajouter aux favoris', 'library_unfavorite': 'Retirer des favoris',
    'library_rename': 'Renommer', 'library_rename_confirm': 'Enregistrer',
    'library_resumable': 'Jeu suspendu : reprendre là où tu en étais',
    'library_game_settings': 'Paramètres du jeu',
    'bios_region_japan': 'Japon', 'bios_region_usa': 'États-Unis',
    'bios_region_asia': 'Asie', 'bios_region_china': 'Chine', 'bios_region_unknown': 'Région inconnue',
    'settings_section_virtual_pad': 'Commandes tactiles', 'settings_section_controllers': 'Manettes',
    'settings_section_rendering': 'Rendu graphique', 'settings_section_filtering': 'Textures et filtrage',
    'settings_section_display': 'Affichage', 'settings_section_renderer_options': 'Options du moteur graphique',
    'settings_section_post_processing': 'Post-traitement', 'settings_section_speed': 'Vitesse',
    'settings_section_speedhacks': 'Optimisations de vitesse', 'settings_section_cpu_accuracy': 'Précision du processeur',
    'settings_section_volume': 'Volume', 'settings_section_audio_output': 'Sortie audio',
    'settings_opt_stretch': 'Étirer', 'settings_opt_custom': 'Personnalisé',
    'settings_opt_nearest': 'Au plus proche', 'settings_opt_minimum': 'Minimum',
    'settings_opt_basic': 'Basique', 'settings_opt_medium': 'Moyen', 'settings_opt_high': 'Élevé',
    'settings_opt_full': 'Complet', 'settings_opt_maximum': 'Maximum',
    'settings_opt_smooth': 'Lissé', 'settings_opt_sharp': 'Net', 'settings_opt_partial': 'Partiel',
    'settings_opt_accurate': 'Précis', 'settings_cancel': 'Annuler', 'settings_ok': 'OK',
}
fr_data = fr.read_text(encoding='utf-8')
known = set(re.findall(r'<string name="([^"]+)"', fr_data))
for key, value in translations.items():
    if key not in known:
        fr_data = fr_data.replace('</resources>', f'    <string name="{key}">{value}</string>\n</resources>')
fr.write_text(fr_data, encoding='utf-8')

print(f"CHANO patch applied. Release-all sites updated: {release_count}")
