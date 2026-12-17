package org.suraksha.wear

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import kotlinx.coroutines.flow.StateFlow
import org.suraksha.wear.suraksha.SurakshaBrain
import org.suraksha.wear.suraksha.SurakshaState
import org.suraksha.wear.suraksha.SurakshaWatchService

/** Passes her taps to [SurakshaBrain], which lives in a foreground service and outlasts this screen. */
class SurakshaViewModel(app: Application) : AndroidViewModel(app) {
    val state: StateFlow<SurakshaState> = SurakshaBrain.state

    fun start() {
        SurakshaWatchService.start(getApplication())
        SurakshaBrain.start(getApplication())
    }

    fun heard(text: String) = SurakshaBrain.heard(text)

    fun accept() = SurakshaBrain.accept()

    fun decline() = SurakshaBrain.decline()

    fun hear() = SurakshaBrain.hear()

    fun help() = SurakshaBrain.help()

    fun okay() {
        SurakshaBrain.okay()
        SurakshaWatchService.clearFallScreen(getApplication())
    }

    fun practiseFall() = SurakshaBrain.practiseFall()
}
