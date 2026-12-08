package com.chano.ps2

import android.hardware.input.InputManager
import android.os.Bundle
import android.view.InputDevice
import android.view.KeyEvent
import android.view.MotionEvent
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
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

    // Laisse Android Compose recevoir les boutons de navigation de la télécommande et du Gamepad.
    override fun dispatchKeyEvent(event: KeyEvent): Boolean = super.dispatchKeyEvent(event)
    override fun dispatchGenericMotionEvent(event: MotionEvent): Boolean = super.dispatchGenericMotionEvent(event)

    override fun onDestroy() {
        if (::inputManager.isInitialized) inputManager.unregisterInputDeviceListener(this)
        super.onDestroy()
    }
}

@Composable
private fun ChanoHome(controllers: List<String>, onRefresh: () -> Unit) {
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
                    Button(onClick = onRefresh) { Text("Rechercher les manettes") }
                    if (controllers.isEmpty()) Text("Aucune manette détectée.", color = Color.LightGray)
                    else LazyColumn { items(controllers) { name -> Card(Modifier.fillMaxWidth()) { Text(name, Modifier.padding(16.dp), color = Color.White) } } }
                    Text("Ports Joueur 1 et Joueur 2 prévus ; le jeu doit prendre en charge deux joueurs.", color = Color.LightGray)
                }
                "Graphismes" -> {
                    Text("Chano Graphics Enhancer", color = Color(0xFF35D0BA))
                    Text("Profils prévus : Compatibilité, Équilibré, HD et Ultra HD jusqu'à 6x selon le matériel.", color = Color.White)
                }
                "Jeux PS2" -> Text("Importe uniquement un BIOS et des jeux que tu es autorisé à utiliser.", color = Color.White)
                "Paramètres" -> Text("Interface française • Android TV • fonctionnement hors ligne visé", color = Color.White)
                else -> {
                    Text("Bienvenue dans ton centre de jeu PlayStation 2.", color = Color.White, fontSize = 20.sp)
                    Text("Base Android TV en construction. Le moteur PS2 n'est pas encore intégré.", color = Color.LightGray)
                }
            }
        }
    }
}
