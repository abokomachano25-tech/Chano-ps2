package com.chano.ps2

import android.content.Context
import android.database.Cursor
import android.hardware.input.InputManager
import android.net.Uri
import android.os.Bundle
import android.provider.OpenableColumns
import android.view.InputDevice
import android.view.KeyEvent
import android.view.MotionEvent
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.util.Locale

class MainActivity : ComponentActivity(), InputManager.InputDeviceListener {
    private val controllers = mutableStateListOf<String>()
    private lateinit var inputManager: InputManager

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        inputManager = getSystemService(INPUT_SERVICE) as InputManager
        inputManager.registerInputDeviceListener(this, null)
        refreshControllers()
        setContent {
            MaterialTheme(colorScheme = darkColorScheme(primary = Color(0xFF35D0BA), background = Color(0xFF101522), surface = Color(0xFF1A2333))) {
                ChanoHome(controllers, ::refreshControllers)
            }
        }
    }

    private fun refreshControllers() {
        val found = InputDevice.getDeviceIds().mapNotNull { id ->
            val device = InputDevice.getDevice(id) ?: return@mapNotNull null
            val sources = device.sources
            val gamepad = sources and InputDevice.SOURCE_GAMEPAD == InputDevice.SOURCE_GAMEPAD
            val joystick = sources and InputDevice.SOURCE_JOYSTICK == InputDevice.SOURCE_JOYSTICK
            if (gamepad || joystick) device.name else null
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
private fun ChanoHome(controllers: List<String>, onRefresh: () -> Unit) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val prefs = remember { context.getSharedPreferences("chano_library", Context.MODE_PRIVATE) }
    var tab by remember { mutableStateOf("Accueil") }
    var biosName by remember { mutableStateOf(prefs.getString("bios_name", null)) }
    var gameNames by remember { mutableStateOf(prefs.getStringSet("game_names", emptySet())?.toList() ?: emptyList()) }
    var message by remember { mutableStateOf<String?>(null) }
    var busy by remember { mutableStateOf(false) }

    val biosPicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            scope.launch {
                busy = true
                message = null
                val result = withContext(Dispatchers.IO) { importSelectedFile(context, uri, "bios", setOf("bin")) }
                result.onSuccess { file ->
                    biosName = file.name
                    prefs.edit().putString("bios_name", file.name).apply()
                    message = "BIOS importé : ${file.name}"
                }.onFailure { message = it.message ?: "Impossible d'importer ce BIOS." }
                busy = false
            }
        }
    }

    val gamePicker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) {
            scope.launch {
                busy = true
                message = null
                val result = withContext(Dispatchers.IO) { importSelectedFile(context, uri, "games", setOf("iso", "chd", "cso", "bin")) }
                result.onSuccess { file ->
                    gameNames = (gameNames + file.name).distinct()
                    prefs.edit().putStringSet("game_names", gameNames.toSet()).apply()
                    message = "Jeu ajouté à la bibliothèque : ${file.name}"
                }.onFailure { message = it.message ?: "Impossible d'importer ce jeu." }
                busy = false
            }
        }
    }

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
                    Button(onClick = onRefresh) { Text("Rechercher les manettes") }
                    if (controllers.isEmpty()) Text("Aucune manette détectée.", color = Color.LightGray)
                    else LazyColumn { items(controllers) { name -> Card(Modifier.fillMaxWidth()) { Text(name, Modifier.padding(16.dp), color = Color.White) } } }
                    Text("La détection est disponible. Le raccordement des ports Joueur 1 et Joueur 2 au moteur reste à finaliser.", color = Color.LightGray)
                }
                "Graphismes" -> {
                    Text("Chano Graphics Enhancer", color = Color(0xFF35D0BA))
                    Text("Profils prévus : Compatibilité, Équilibré, HD et Ultra HD jusqu'à 6x selon le matériel. Les options ne sont pas encore reliées au moteur.", color = Color.White)
                }
                "Jeux PS2" -> {
                    Text("BIOS PS2", color = Color(0xFF35D0BA), fontSize = 22.sp)
                    Text(if (biosName == null) "Aucun BIOS importé. Un BIOS PS2 personnel est nécessaire pour démarrer l'émulation." else "BIOS sélectionné : $biosName", color = Color.White)
                    Button(onClick = { biosPicker.launch(arrayOf("application/octet-stream", "*/*")) }, enabled = !busy) { Text("Importer mon BIOS (.bin)") }
                    Spacer(Modifier.height(8.dp))
                    Text("Bibliothèque de jeux", color = Color(0xFF35D0BA), fontSize = 22.sp)
                    Button(onClick = { gamePicker.launch(arrayOf("application/octet-stream", "*/*")) }, enabled = !busy) { Text("Ajouter un jeu PS2") }
                    if (gameNames.isEmpty()) Text("Aucun jeu ajouté. Tu peux importer tes propres fichiers ISO, CHD, CSO ou BIN.", color = Color.LightGray)
                    else LazyColumn { items(gameNames) { name -> Card(Modifier.fillMaxWidth()) { Text(name, Modifier.padding(14.dp), color = Color.White) } } }
                    Text("L'importation range les fichiers dans le stockage privé de CHANO ps2. Le lancement des jeux sera activé après la connexion complète du moteur.", color = Color.LightGray)
                }
                "Paramètres" -> Text("Interface française • Android TV • fonctionnement hors ligne visé. Le BIOS reste stocké localement sur l'appareil.", color = Color.White)
                else -> {
                    Text("Bienvenue dans ton centre de jeu PlayStation 2.", color = Color.White, fontSize = 20.sp)
                    Text(if (biosName == null) "Étape nécessaire : importer ton BIOS PS2 personnel dans l'onglet Jeux PS2." else "BIOS importé : $biosName", color = Color.LightGray)
                    Text("Ajoute ensuite tes jeux PS2 dans la bibliothèque. Le moteur natif est en cours d'intégration.", color = Color.LightGray)
                }
            }
            if (busy) CircularProgressIndicator()
            message?.let { Text(it, color = Color(0xFF35D0BA)) }
        }
    }
}

private fun importSelectedFile(context: Context, uri: Uri, folderName: String, allowedExtensions: Set<String>): Result<File> = runCatching {
    val displayName = queryDisplayName(context, uri) ?: "import-${System.currentTimeMillis()}"
    val extension = displayName.substringAfterLast('.', "").lowercase(Locale.ROOT)
    require(extension in allowedExtensions) { "Format non accepté. Formats autorisés : ${allowedExtensions.joinToString()}." }
    val targetDir = File(context.filesDir, folderName).apply { mkdirs() }
    val safeName = displayName.replace(Regex("[^A-Za-z0-9._-]"), "_")
    val target = File(targetDir, safeName)
    val temporary = File(targetDir, "$safeName.tmp")
    context.contentResolver.openInputStream(uri)?.use { input ->
        temporary.outputStream().buffered().use { output -> input.copyTo(output) }
    } ?: error("Le fichier sélectionné est inaccessible.")
    require(temporary.length() > 0L) { "Le fichier sélectionné est vide." }
    if (folderName == "bios") {
        require(temporary.length() in 1_000_000L..16_000_000L) { "La taille du fichier ne ressemble pas à celle d'un BIOS PS2 valide." }
    }
    if (target.exists()) target.delete()
    check(temporary.renameTo(target)) { "Impossible d'enregistrer le fichier importé." }
    target
}

private fun queryDisplayName(context: Context, uri: Uri): String? {
    var cursor: Cursor? = null
    return try {
        cursor = context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)
        if (cursor != null && cursor.moveToFirst()) cursor.getString(0) else null
    } finally {
        cursor?.close()
    }
}
