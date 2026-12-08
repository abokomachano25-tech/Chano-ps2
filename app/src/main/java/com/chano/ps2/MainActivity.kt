package com.chano.ps2

import android.hardware.input.InputManager
import android.net.Uri
import android.os.Bundle
import android.provider.OpenableColumns
import android.view.InputDevice
import android.view.KeyEvent
import android.view.MotionEvent
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import java.io.File
import java.util.Locale

class MainActivity : ComponentActivity(), InputManager.InputDeviceListener {
    private val controllers = mutableStateListOf<String>()
    private val games = mutableStateListOf<String>()
    private var biosReady by mutableStateOf(false)
    private lateinit var inputManager: InputManager
    private val gameExtensions = setOf("iso", "chd", "cso", "bin", "cue")

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        inputManager = getSystemService(INPUT_SERVICE) as InputManager
        inputManager.registerInputDeviceListener(this, null)
        refreshControllers()
        installBundledBiosIfAvailable()
        refreshLibrary()

        val gamePicker = registerForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
            if (uri != null) importSelectedFile(uri, "games", gameExtensions)
        }
        val biosPicker = registerForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
            if (uri != null) importSelectedFile(uri, "bios", setOf("bin"))
        }

        setContent {
            MaterialTheme(colorScheme = darkColorScheme(primary = Color(0xFF35D0BA), background = Color(0xFF101522), surface = Color(0xFF1A2333))) {
                ChanoHome(
                    controllers = controllers,
                    games = games,
                    biosReady = biosReady,
                    onRefreshControllers = ::refreshControllers,
                    onImportGame = { gamePicker.launch(arrayOf("*/*")) },
                    onImportBios = { biosPicker.launch(arrayOf("*/*")) }
                )
            }
        }
    }

    private fun importSelectedFile(uri: Uri, folder: String, allowed: Set<String>) {
        try {
            val displayName = contentResolver.query(uri, null, null, null, null)?.use { cursor ->
                val index = cursor.getColumnIndex(OpenableColumns.DISPLAY_NAME)
                if (index >= 0 && cursor.moveToFirst()) cursor.getString(index) else null
            } ?: "fichier_${System.currentTimeMillis()}"
            val extension = displayName.substringAfterLast('.', "").lowercase(Locale.ROOT)
            if (extension !in allowed) return

            val destinationDir = File(getExternalFilesDir(null) ?: filesDir, folder)
            if (!destinationDir.exists()) destinationDir.mkdirs()
            val safeName = displayName.replace(Regex("[^A-Za-z0-9._-]"), "_")
            val destination = File(destinationDir, safeName)
            contentResolver.openInputStream(uri)?.use { input ->
                destination.outputStream().buffered().use { output -> input.copyTo(output) }
            } ?: return
            refreshLibrary()
        } catch (_: Exception) {
            // A failed import can be retried by selecting the file again.
        }
    }

    /** Copies the privately bundled BIOS into app storage on first launch. */
    private fun installBundledBiosIfAvailable() {
        val destinationDir = File(getExternalFilesDir(null) ?: filesDir, "bios")
        val destination = File(destinationDir, "SCPH-70004_BIOS_V12_PAL_200.BIN")
        if (destination.exists() && destination.length() > 0L) return
        try {
            assets.open("bios/SCPH-70004_BIOS_V12_PAL_200.BIN").use { input ->
                if (!destinationDir.exists()) destinationDir.mkdirs()
                destination.outputStream().buffered().use { output -> input.copyTo(output) }
            }
        } catch (_: java.io.IOException) {
            // Public builds omit the personal BIOS asset; manual import remains available.
        }
    }

    private fun refreshLibrary() {
        val root = getExternalFilesDir(null) ?: filesDir
        val gameDir = File(root, "games")
        games.clear()
        games.addAll(gameDir.listFiles()?.filter { it.isFile }?.map { it.name }?.sorted().orEmpty())
        biosReady = File(root, "bios").listFiles()?.any { it.isFile && it.extension.equals("bin", true) } == true
    }

    private fun refreshControllers() {
        val found = buildList {
            for (id in InputDevice.getDeviceIds()) {
                val device = InputDevice.getDevice(id) ?: continue
                val sources = device.sources
                val gamepad = sources and InputDevice.SOURCE_GAMEPAD == InputDevice.SOURCE_GAMEPAD
                val joystick = sources and InputDevice.SOURCE_JOYSTICK == InputDevice.SOURCE_JOYSTICK
                if (gamepad || joystick) add(device.name)
            }
        }.distinct()
        controllers.clear()
        controllers.addAll(found)
    }

    override fun onInputDeviceAdded(deviceId: Int) = refreshControllers()
    override fun onInputDeviceRemoved(deviceId: Int) = refreshControllers()
    override fun onInputDeviceChanged(deviceId: Int) = refreshControllers()
    override fun dispatchKeyEvent(event: KeyEvent): Boolean = super.dispatchKeyEvent(event)
    override fun dispatchGenericMotionEvent(event: MotionEvent): Boolean = super.dispatchGenericMotionEvent(event)

    override fun onDestroy() {
        if (::inputManager.isInitialized) inputManager.unregisterInputDeviceListener(this)
        super.onDestroy()
    }
}

@Composable
private fun ChanoHome(
    controllers: List<String>,
    games: List<String>,
    biosReady: Boolean,
    onRefreshControllers: () -> Unit,
    onImportGame: () -> Unit,
    onImportBios: () -> Unit
) {
    var tab by remember { mutableStateOf("Accueil") }
    Row(Modifier.fillMaxSize().background(Color(0xFF101522)).padding(28.dp), horizontalArrangement = Arrangement.spacedBy(24.dp)) {
        Column(Modifier.width(230.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text("CHANO ps2", color = Color(0xFF35D0BA), fontSize = 28.sp)
            listOf("Accueil", "Jeux PS2", "Manettes", "Graphismes", "Paramètres").forEach { name ->
                Button(onClick = { tab = name }, modifier = Modifier.fillMaxWidth()) { Text(name) }
            }
        }
        Column(Modifier.weight(1f).fillMaxHeight(), verticalArrangement = Arrangement.spacedBy(16.dp)) {
            Text(tab, color = Color.White, fontSize = 30.sp)
            when (tab) {
                "Manettes" -> {
                    Text("Détection des manettes USB et Bluetooth", color = Color.White)
                    Button(onClick = onRefreshControllers) { Text("Rechercher les manettes") }
                    if (controllers.isEmpty()) Text("Aucune manette détectée.", color = Color.LightGray)
                    else LazyColumn { items(controllers) { name -> Card(Modifier.fillMaxWidth()) { Text(name, Modifier.padding(16.dp), color = Color.White) } } }
                    Text("La répartition Joueur 1 / Joueur 2 sera reliée aux ports du moteur PS2.", color = Color.LightGray)
                }
                "Graphismes" -> {
                    Text("Chano Graphics Enhancer", color = Color(0xFF35D0BA))
                    Text("Profils prévus : Compatibilité, Équilibré, HD et Ultra HD jusqu'à 6x selon le matériel.", color = Color.White)
                }
                "Jeux PS2" -> {
                    Text("Ajoute tes propres fichiers de jeux et ton BIOS PS2.", color = Color.White)
                    Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        Button(onClick = onImportGame) { Text("Importer un jeu") }
                        Button(onClick = onImportBios) { Text("Importer le BIOS") }
                    }
                    Text(if (biosReady) "BIOS importé" else "BIOS non importé", color = if (biosReady) Color(0xFF35D0BA) else Color.LightGray)
                    Text("Formats acceptés : ISO, CHD, CSO, BIN et CUE.", color = Color.LightGray)
                    if (games.isEmpty()) Text("Aucun jeu importé pour le moment.", color = Color.LightGray)
                    else LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        items(games) { name -> Card(Modifier.fillMaxWidth()) { Text(name, Modifier.padding(14.dp), color = Color.White) } }
                    }
                    Text("Les fichiers sont copiés dans le stockage privé de CHANO ps2. Prévois assez d'espace libre.", color = Color.LightGray, fontSize = 12.sp)
                }
                "Paramètres" -> Text("Interface française • Android TV • fonctionnement hors ligne visé", color = Color.White)
                else -> {
                    Text("Bienvenue dans ton centre de jeu PlayStation 2.", color = Color.White, fontSize = 20.sp)
                    Text("Importe ton BIOS et tes jeux dans l'onglet Jeux PS2. Le raccordement du moteur d'émulation est en cours.", color = Color.LightGray)
                }
            }
        }
    }
}
