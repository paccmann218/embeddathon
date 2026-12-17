package org.suraksha.wear

import android.Manifest
import android.app.RemoteInput
import android.os.Build
import android.os.Bundle
import android.view.WindowManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.viewModels
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.wear.input.RemoteInputIntentHelper
import org.suraksha.wear.ui.SurakshaWatchScreen
import org.suraksha.wear.ui.Words

class MainActivity : ComponentActivity() {
    private val viewModel: SurakshaViewModel by viewModels()

    private val permissions =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) { /* it works without it */ }

    /**
     * The watch's own input screen, where she can dictate, type or draw letters. The watch does that
     * part itself, and this app receives only the finished text. It has no microphone permission.
     */
    private val input = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
        val text = result.data?.let { RemoteInput.getResultsFromIntent(it) }?.getCharSequence(INPUT)
        if (!text.isNullOrBlank()) viewModel.heard(text.toString().trim())
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            // Without this, a fall cannot raise the watch face by itself.
            permissions.launch(Manifest.permission.POST_NOTIFICATIONS)
        }
        viewModel.start()

        setContent {
            val state by viewModel.state.collectAsState()
            SurakshaWatchScreen(
                state = state,
                onTalk = { askForText(if (state.paired) Words.TALK.text else Words.PAIR.text) },
                onAccept = viewModel::accept,
                onDecline = viewModel::decline,
                onHear = viewModel::hear,
                onHelp = viewModel::help,
                onOkay = viewModel::okay,
                onPractiseFall = viewModel::practiseFall,
            )
        }
    }

    private fun askForText(label: String) {
        val intent = RemoteInputIntentHelper.createActionRemoteInputIntent()
        RemoteInputIntentHelper.putRemoteInputsExtra(intent, listOf(RemoteInput.Builder(INPUT).setLabel(label).build()))
        input.launch(intent)
    }

    private companion object {
        const val INPUT = "said"
    }
}
