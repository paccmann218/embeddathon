package org.suraksha.wear.suraksha

import android.annotation.SuppressLint
import android.content.Context
import android.os.Build
import android.os.VibrationEffect
import android.os.Vibrator
import android.os.VibratorManager
import android.util.Log
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import org.suraksha.wear.audio.VoicePlayer
import org.suraksha.wear.data.SurakshaHttp
import org.suraksha.wear.health.FallDetector
import org.suraksha.wear.ui.SpokenLines
import org.suraksha.wear.ui.Words

/** One thing she can agree to on the watch. Anything bigger is left for the tablet. */
data class Offer(val label: String, val run: (SurakshaHttp) -> JSONObject?)

/** What the watch is doing right now. The screen draws this and nothing else. */
data class SurakshaState(
    val paired: Boolean = false,
    val thinking: Boolean = false,
    val playing: Boolean = false,
    /** A fall is being dealt with: the face goes red. */
    val fallAlert: Boolean = false,
    val status: String = Words.QUIET.text,
    /** The one line on screen right now. The whole reply stays in [transcript]. */
    val line: String = "",
    val lineIndex: Int = 0,
    val transcript: List<String> = emptyList(),
    val offer: Offer? = null,
    val helpOffered: Boolean = false,
    /** A family recording that goes with the last reply. */
    val voiceNoteId: String? = null,
)

/**
 * Owned by the process, not the screen. A fall happens when nobody is looking at the watch: the wrist
 * drops, Wear OS returns to the clock and the activity is gone. [SurakshaWatchService] keeps this alive.
 *
 * Every Context held here is the application context, so keeping it in this singleton is not a leak.
 */
@SuppressLint("StaticFieldLeak")
object SurakshaBrain {
    private const val TAG = "SurakshaBrain"
    private const val POLL_MS = 15_000L
    private const val REARM_MS = 60_000L

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private val _state = MutableStateFlow(SurakshaState())
    val state: StateFlow<SurakshaState> = _state.asStateFlow()

    private lateinit var appContext: Context
    private lateinit var http: SurakshaHttp
    private lateinit var fallDetector: FallDetector
    private val voice = VoicePlayer()
    private val waiting = ArrayDeque<JSONObject>()
    private var turn: Job? = null
    private var lines: Job? = null
    private var poll: Job? = null
    private var started = false

    /** Set by the service, so a fall can raise the red screen while the app is closed. */
    @Volatile
    var onFallAlert: (() -> Unit)? = null

    fun start(context: Context) {
        if (started) return
        started = true
        appContext = context.applicationContext
        http = SurakshaHttp(appContext, Words.language)
        fallDetector = FallDetector(appContext) { scope.launch { fall() } }
        fallDetector.start()
        _state.update { it.copy(paired = http.paired, status = if (http.paired) Words.QUIET.text else Words.PAIR.text) }
        poll = scope.launch {
            while (isActive) {
                delay(POLL_MS)
                if (!http.paired) continue
                waiting.addAll(withContext(Dispatchers.IO) { http.messages() })
                showNextMessage()
            }
        }
    }

    /** What she said or typed, as text, from the watch's own input screen. */
    fun heard(text: String) {
        if (!http.paired) {
            pair(text)
        } else {
            request { it.say(text) }
        }
    }

    fun accept() {
        val offer = _state.value.offer ?: return
        request(offer.run)
    }

    fun decline() = _state.update { it.copy(offer = null, helpOffered = false) }

    fun okay() = request { it.okay() }

    fun help() = request { it.help() }

    /** The same path as a real fall, for practice. */
    fun practiseFall() = fall()

    fun hear() {
        val note = _state.value.voiceNoteId ?: return
        scope.launch {
            val file = withContext(Dispatchers.IO) { http.voice(note) }
            if (file == null) {
                _state.update { it.copy(status = Words.FAILED.text) }
                return@launch
            }
            _state.update { it.copy(playing = true) }
            voice.play(file) { _state.update { it.copy(playing = false) } }
        }
    }

    private fun pair(text: String) {
        val code = text.filter { it.isDigit() }
        scope.launch {
            _state.update { it.copy(thinking = true, status = Words.THINKING.text) }
            val ok = code.length == 6 && withContext(Dispatchers.IO) { http.pair(code) }
            _state.update {
                it.copy(thinking = false, paired = ok, status = if (ok) Words.QUIET.text else Words.WRONG_CODE.text)
            }
        }
    }

    /** The red face comes first, before the network is even touched. */
    private fun fall() {
        if (!http.paired) return
        fallDetector.disarm()
        waiting.clear()
        _state.update {
            it.copy(fallAlert = true, transcript = emptyList(), line = "", offer = null, voiceNoteId = null)
        }
        onFallAlert?.invoke()
        buzz()
        request { it.fall() }
        scope.launch {
            delay(REARM_MS)
            fallDetector.rearm()
        }
    }

    private fun request(send: (SurakshaHttp) -> JSONObject?) {
        turn?.cancel()
        voice.stop()
        _state.update {
            it.copy(thinking = true, playing = false, status = Words.THINKING.text, offer = null, helpOffered = false, voiceNoteId = null)
        }
        turn = scope.launch {
            val body = withContext(Dispatchers.IO) { send(http) }
            if (body == null) {
                // A failed "I'm okay" must not look as if it worked: the family may still be called.
                _state.update {
                    it.copy(
                        thinking = false,
                        paired = http.paired,
                        status = if (http.paired) Words.FAILED.text else Words.PAIR.text,
                    )
                }
                return@launch
            }
            show(body)
            showNextMessage()
        }
    }

    private fun show(body: JSONObject) {
        val reply = body.optJSONObject("reply")?.optString("text").orEmpty()
        val memory = body.optJSONObject("memory")
        val spoken = listOf(reply, memory?.optString("text").orEmpty()).filter { it.isNotBlank() }
        val bigger = body.has("options") || body.optJSONObject("offer")?.optString("kind") in LEFT_FOR_TABLET
        _state.update {
            it.copy(
                thinking = false,
                // Only the server can say the alarm is over.
                fallAlert = it.fallAlert && body.optJSONObject("reply")?.optString("key") != "fall_ok",
                transcript = it.transcript + spoken,
                offer = offerIn(body),
                helpOffered = body.optBoolean("maybe_help") || body.optJSONObject("offer")?.optString("kind") == "call_for_help",
                voiceNoteId = memory?.textOrNull("voice_note_id"),
                status = if (bigger) Words.ON_TABLET.text else Words.QUIET.text,
            )
        }
        reveal(spoken)
    }

    private fun offerIn(body: JSONObject): Offer? {
        val offer = body.optJSONObject("offer") ?: return null
        return when (offer.optString("kind")) {
            "ask_family" -> {
                val question = offer.optString("question_id")
                val member = offer.optString("member_id")
                Offer(Words.YES.text) { it.askFamily(question, member) }
            }
            // One medicine left is one clear question. With more, she picks on the tablet.
            "confirm_medicine" -> body.optJSONArray("medicines")?.takeIf { it.length() == 1 }?.optJSONObject(0)?.let { m ->
                val name = m.optJSONObject("names")?.optString(Words.language).orEmpty()
                Offer("$name: ${Words.YES.text}") { it.medicineTaken(m.optString("id")) }
            }
            else -> null
        }
    }

    /** An answer from family, or a reminder: buzz, show it, and offer the recording if there is one. */
    private fun showNextMessage() {
        if (_state.value.thinking || _state.value.fallAlert || _state.value.offer != null) return
        val message = waiting.removeFirstOrNull() ?: return
        buzz()
        val said = listOf(message.optString("title"), message.optString("body")).filter { it.isNotBlank() }
        _state.update {
            it.copy(
                transcript = it.transcript + said,
                voiceNoteId = message.optJSONObject("data")?.textOrNull("voice_note_id"),
                status = Words.QUIET.text,
            )
        }
        reveal(said)
    }

    private fun reveal(said: List<String>) {
        lines?.cancel()
        lines = scope.launch {
            val pieces = said.flatMap { SpokenLines.split(it) }
            val times = SpokenLines.timings(pieces, 0)
            pieces.forEachIndexed { i, piece ->
                _state.update { it.copy(line = piece, lineIndex = it.lineIndex + 1) }
                // The last line stays, so she can read it in her own time.
                if (i < pieces.lastIndex) delay(times[i])
            }
        }
    }

    private fun buzz() {
        try {
            val vibrator = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                (appContext.getSystemService(Context.VIBRATOR_MANAGER_SERVICE) as VibratorManager).defaultVibrator
            } else {
                @Suppress("DEPRECATION") appContext.getSystemService(Context.VIBRATOR_SERVICE) as Vibrator
            }
            vibrator.vibrate(VibrationEffect.createWaveform(longArrayOf(0, 180, 120, 180), -1))
        } catch (e: Exception) {
            Log.w(TAG, "Could not vibrate", e)
        }
    }

    private fun JSONObject.textOrNull(key: String): String? = if (isNull(key)) null else optString(key).ifBlank { null }

    private val LEFT_FOR_TABLET = setOf("ask_or_remember", "send_message", "open_memories", "pin")
}
