#!/usr/bin/env python3
"""Apply CHANO branding, French core strings, bundled personal BIOS support and P2 input to Ametrine."""
from pathlib import Path
import re
import sys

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

# Use Android SDK 37 required by current AndroidX dependencies; the app still targets API 34.
for module_gradle in (root / "app/build.gradle.kts", root / "emucore/build.gradle.kts"):
    module_data = module_gradle.read_text(encoding="utf-8")
    count = module_data.count("version = release(37)")
    if count != 1:
        raise SystemExit(f"Could not set compile SDK 37 in {module_gradle}")
    module_data = module_data.replace("version = release(37)", "version = release(36)")
    if count != 1:
        raise SystemExit(f"Could not set compile SDK 37 in {module_gradle}")
    module_gradle.write_text(module_data, encoding="utf-8")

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

strings = root / "app/src/main/res/values/strings.xml"
replace_once(strings, '<string name="app_name">Ametrine</string>', '<string name="app_name">CHANO ps2</string>')

# Keep the user's own BIOS private: if supplied to a private build it is installed and selected
# automatically on first library scan. Public builds simply keep the manual BIOS import path.
bios_repo = root / "app/src/main/java/com/kira3/ametrine/data/BiosRepository.kt"
replace_once(bios_repo,
    '    private val contentResolver = context.applicationContext.contentResolver',
    '    private val appContext = context.applicationContext\n    private val contentResolver = appContext.contentResolver')
replace_once(bios_repo,
    '    suspend fun installed(): List<Bios> = withContext(Dispatchers.IO) {\n        core.biosDir.listFiles().orEmpty()',
    '    suspend fun installed(): List<Bios> = withContext(Dispatchers.IO) {\n        installBundledBiosIfAvailable()\n        core.biosDir.listFiles().orEmpty()')
data = bios_repo.read_text(encoding="utf-8")
marker = '    private suspend fun readInstalled(name: String): Bios? {'
if data.count(marker) != 1:
    raise SystemExit("Could not locate BIOS repository insertion point")
installer = '''    private suspend fun installBundledBiosIfAvailable() {
        val name = "SCPH-70004_BIOS_V12_PAL_200.BIN"
        val target = File(core.biosDir, name)
        if (!target.isFile || target.length() != 4_194_304L) {
            val temp = File(core.biosDir, "$name.tmp")
            runCatching {
                core.biosDir.mkdirs()
                appContext.assets.open("bios/$name").use { input ->
                    temp.outputStream().buffered().use { output -> input.copyTo(output) }
                }
                if (temp.length() == 4_194_304L) {
                    if (target.exists()) target.delete()
                    check(temp.renameTo(target)) { "Could not install bundled BIOS" }
                } else {
                    temp.delete()
                }
            }.onFailure { temp.delete() } // Public builds do not contain a private BIOS asset.
        }
        if (target.isFile && target.length() == 4_194_304L &&
            preferences.biosFileName.first() == null
        ) {
            preferences.setBiosFileName(name)
        }
    }

'''
data = data.replace(marker, installer + marker)
bios_repo.write_text(data, encoding="utf-8")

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

print(f"CHANO patch applied. Release-all sites updated: {release_count}")
