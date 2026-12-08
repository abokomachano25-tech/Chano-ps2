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
banner.write_text('''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="320dp" android:height="180dp" android:viewportWidth="320" android:viewportHeight="180">
    <path android:fillColor="#101522" android:pathData="M0,0h320v180h-320z"/>
    <path android:fillColor="#35D0BA" android:pathData="M38,67h62c13,0 22,8 25,21l7,27c2,9 -8,16 -16,10l-21,-16h-52l-21,16c-8,6 -18,-1 -16,-10l7,-27c3,-13 12,-21 25,-21z"/>
    <path android:fillColor="#101522" android:pathData="M55,79h10v30h-10zM45,89h30v10h-30z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M158,65h8v50h-8zM174,65h8v50h-8zM190,65h8v50h-8zM206,65h8v50h-8z"/>
</vector>
''', encoding="utf-8")
ET.parse(manifest)
ET.parse(banner)

strings = root / "app/src/main/res/values/strings.xml"
replace_once(strings, '<string name="app_name">Ametrine</string>', '<string name="app_name">CHANO ps2</string>')

# BIOS is deliberately not bundled or auto-installed. Users import their own BIOS
# through the emulator's existing BIOS screen / file picker.

# Optional browser-based iPhone controller, isolated to the local Wi-Fi network.
wifi = root / "app/src/main/java/com/kira3/ametrine/emulation/input/ChanoWifiPadServer.kt"
wifi.parent.mkdir(parents=True, exist_ok=True)
wifi.write_text(r'''package com.kira3.ametrine.emulation.input

import android.util.Log
import com.kira3.ametrine.emucore.EmulatorCore
import com.kira3.ametrine.emucore.PadButton
import com.kira3.ametrine.emucore.PadStick
import java.io.BufferedReader
import java.io.InputStreamReader
import java.net.Inet4Address
import java.net.NetworkInterface
import java.net.ServerSocket
import java.net.URLDecoder
import java.security.SecureRandom
import java.util.Collections
import kotlin.concurrent.thread

/** Token-protected browser gamepad. It works offline on the same LAN as the TV. */
class ChanoWifiPadServer(private val core: EmulatorCore) {
    private val socket = ServerSocket(0)
    private val token = ByteArray(16).also { SecureRandom().nextBytes(it) }.joinToString("") { "%02x".format(it) }
    @Volatile private var running = false
    val url: String get() = "http://\${localIp()}: \${socket.localPort}/?k=\$token".replace(": ", ":")
    fun start() {
        if (running) return
        running = true
        thread(name = "ChanoWifiPad", isDaemon = true) {
            while (running) try { socket.accept().use { serve(it) } }
            catch (e: Exception) { if (running) Log.w("ChanoWifiPad", "LAN controller error", e) }
        }
    }
    fun stop() {
        running = false
        runCatching { socket.close() }
        release()
    }
    private fun serve(client: java.net.Socket) {
        client.soTimeout = 2500
        val reader = BufferedReader(InputStreamReader(client.getInputStream(), Charsets.UTF_8))
        val req = reader.readLine()?.split(" ") ?: return
        if (req.size < 2) return
        val method = req[0]
        val target = req[1]
        val params = parse(target.substringAfter("?", ""))
        if (params["k"] != token) { reply(client, 403, "Accès refusé"); return }
        var size = 0
        while (true) {
            val line = reader.readLine() ?: break
            if (line.isEmpty()) break
            if (line.startsWith("Content-Length:", true)) size = line.substringAfter(":").trim().toIntOrNull()?.coerceIn(0, 2048) ?: 0
        }
        when {
            method == "GET" && target.substringBefore("?") == "/" -> reply(client, 200, page())
            method == "POST" && target.substringBefore("?") == "/input" -> {
                val chars = CharArray(size); var n = 0
                while (n < size) { val got = reader.read(chars, n, size - n); if (got <= 0) break; n += got }
                input(parse(String(chars, 0, n))); reply(client, 200, "OK")
            }
            else -> reply(client, 404, "Introuvable")
        }
    }
    private fun parse(s: String) = s.split("&").filter { it.isNotBlank() }.associate {
        URLDecoder.decode(it.substringBefore("="), "UTF-8") to URLDecoder.decode(it.substringAfter("=", ""), "UTF-8")
    }
    private fun input(v: Map<String, String>) {
        val held = v["buttons"].orEmpty().split(",").toSet()
        val map = mapOf("up" to PadButton.Up, "down" to PadButton.Down, "left" to PadButton.Left,
            "right" to PadButton.Right, "cross" to PadButton.Cross, "circle" to PadButton.Circle,
            "square" to PadButton.Square, "triangle" to PadButton.Triangle, "l1" to PadButton.L1,
            "r1" to PadButton.R1, "start" to PadButton.Start, "select" to PadButton.Select)
        map.forEach { (name, button) -> core.setPadButton(1, button, name in held) }
        core.setPadStick(1, PadStick.Left, v["x"]?.toFloatOrNull()?.coerceIn(-1f, 1f) ?: 0f,
            v["y"]?.toFloatOrNull()?.coerceIn(-1f, 1f) ?: 0f)
    }
    private fun release() {
        listOf(PadButton.Up, PadButton.Down, PadButton.Left, PadButton.Right, PadButton.Cross,
            PadButton.Circle, PadButton.Square, PadButton.Triangle, PadButton.L1, PadButton.R1,
            PadButton.Start, PadButton.Select).forEach { core.setPadButton(1, it, false) }
        core.setPadStick(1, PadStick.Left, 0f, 0f)
    }
    private fun reply(client: java.net.Socket, code: Int, body: String) {
        val bytes = body.toByteArray(Charsets.UTF_8)
        val reason = if (code == 200) "OK" else if (code == 403) "Forbidden" else "Not Found"
        val head = "HTTP/1.1 \$code \$reason\\r\\nContent-Type: text/html; charset=utf-8\\r\\nContent-Length: \${bytes.size}\\r\\nConnection: close\\r\\nCache-Control: no-store\\r\\n\\r\\n"
        client.getOutputStream().apply { write(head.toByteArray(Charsets.US_ASCII)); write(bytes); flush() }
    }
    private fun localIp(): String = try {
        Collections.list(NetworkInterface.getNetworkInterfaces()).asSequence()
            .filter { it.isUp && !it.isLoopback }
            .flatMap { Collections.list(it.inetAddresses).asSequence() }
            .filterIsInstance<Inet4Address>().firstOrNull { !it.isLoopbackAddress && !it.isLinkLocalAddress }
            ?.hostAddress ?: "IP_DE_LA_TV"
    } catch (_: Exception) { "IP_DE_LA_TV" }

    private fun page() = """<!doctype html><html lang="fr"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no"><title>CHANO ps2</title>
<style>*{box-sizing:border-box;touch-action:none}body{margin:0;padding:16px;background:#101522;color:white;font:16px system-ui}h2{text-align:center;color:#35d0ba}main{display:grid;grid-template-columns:1fr 1fr;gap:12px;max-width:650px;margin:auto}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}button{min-height:58px;border:1px solid #526078;border-radius:14px;background:#263247;color:white;font-size:18px;font-weight:bold}button.on{background:#168f83}#stick{height:170px;width:170px;max-width:100%;margin:14px auto;border:2px solid #526078;border-radius:50%;position:relative}#nub{position:absolute;left:50%;top:50%;width:60px;height:60px;border-radius:50%;background:#35d0ba;transform:translate(-50%,-50%)}p{text-align:center;color:#35d0ba}</style>
<h2>CHANO ps2 · Joueur 2</h2><p>iPhone et télévision sur le même Wi-Fi</p><main><section><div class="grid"><button data-b="up">▲</button><span></span><span></span><button data-b="left">◀</button><button data-b="down">▼</button><button data-b="right">▶</button></div><div id="stick"><div id="nub"></div></div></section><section><div class="grid"><button data-b="triangle">△</button><span></span><button data-b="square">□</button><button data-b="cross">✕</button><span></span><button data-b="circle">○</button><button data-b="l1">L1</button><button data-b="start">START</button><button data-b="r1">R1</button><button data-b="select">SELECT</button></div></section></main><p id="state">Manette prête</p>
<script>const token=new URLSearchParams(location.search).get("k")||"",held=new Set(),state=document.getElementById("state");let x=0,y=0,busy=false;function send(){if(busy)return;busy=true;fetch("/input?k="+encodeURIComponent(token),{method:"POST",headers:{"Content-Type":"application/x-www-form-urlencoded"},body:new URLSearchParams({buttons:[...held].join(","),x,y})}).then(r=>state.textContent=r.ok?"Manette connectée":"Erreur").catch(()=>state.textContent="Connexion perdue").finally(()=>busy=false)}document.querySelectorAll("[data-b]").forEach(b=>{let n=b.dataset.b;function down(e){e.preventDefault();held.add(n);b.classList.add("on");send()}function up(e){e.preventDefault();held.delete(n);b.classList.remove("on");send()}b.addEventListener("pointerdown",down);b.addEventListener("pointerup",up);b.addEventListener("pointercancel",up)});let stick=document.getElementById("stick"),nub=document.getElementById("nub");function move(e){let r=stick.getBoundingClientRect(),dx=e.clientX-r.left-r.width/2,dy=e.clientY-r.top-r.height/2,lim=r.width*.34,d=Math.hypot(dx,dy);if(d>lim){dx*=lim/d;dy*=lim/d}x=+(dx/lim).toFixed(2);y=+(dy/lim).toFixed(2);nub.style.left=(50+x*34)+"%";nub.style.top=(50+y*34)+"%";send()}function center(){x=0;y=0;nub.style.left="50%";nub.style.top="50%";send()}stick.addEventListener("pointerdown",e=>{stick.setPointerCapture(e.pointerId);move(e)});stick.addEventListener("pointermove",e=>{if(e.buttons)move(e)});stick.addEventListener("pointerup",center);stick.addEventListener("pointercancel",center);setInterval(send,120);</script></html>"""
''', encoding="utf-8")

activity = root / "app/src/main/java/com/kira3/ametrine/emulation/EmulationActivity.kt"
data = activity.read_text(encoding="utf-8")
data = replace_text_once(data, "import com.kira3.ametrine.emulation.input.GamepadInput", "import com.kira3.ametrine.emulation.input.GamepadInput\\nimport com.kira3.ametrine.emulation.input.ChanoWifiPadServer")
data = replace_text_once(data, '    private val gamepad by lazy { GamepadInput(core) }',
    '    private val gamepad by lazy { GamepadInput(core) }\n    private var chanoWifiPad: ChanoWifiPadServer? = null')
data = replace_text_once(data, '    override fun onStart() {\n        super.onStart()',
'''    override fun onStart() {
        super.onStart()
        if (!editPadOnly && recordKey != null && chanoWifiPad == null) {
            runCatching {
                ChanoWifiPadServer(core).also { server ->
                    chanoWifiPad = server
                    server.start()
                    Toast.makeText(this, "Manette iPhone : \${server.url}", Toast.LENGTH_LONG).show()
                }
            }.onFailure { Log.w(TAG, "CHANO Wi-Fi controller failed to start", it) }
        }''')
data = replace_text_once(data, '    override fun onStop() {\n        super.onStop()',
'''    override fun onStop() {
        super.onStop()
        chanoWifiPad?.stop()
        chanoWifiPad = null''')
data = replace_text_once(data, '    override fun onDestroy() {\n        super.onDestroy()',
'''    override fun onDestroy() {
        chanoWifiPad?.stop()
        chanoWifiPad = null
        super.onDestroy()''')
activity.write_text(data, encoding="utf-8")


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
