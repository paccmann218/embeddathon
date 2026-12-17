package org.suraksha.wear.audio

import android.media.AudioAttributes
import android.media.MediaPlayer
import android.util.Log
import java.io.File

/** Plays what a family member recorded. The watch never makes a voice of its own. */
class VoicePlayer {
    private var player: MediaPlayer? = null

    fun play(file: File, onDone: () -> Unit) {
        stop()
        try {
            player = MediaPlayer().apply {
                setAudioAttributes(
                    AudioAttributes.Builder()
                        .setUsage(AudioAttributes.USAGE_MEDIA)
                        .setContentType(AudioAttributes.CONTENT_TYPE_SPEECH)
                        .build(),
                )
                setDataSource(file.path)
                setOnCompletionListener { onDone() }
                prepare()
                start()
            }
        } catch (e: Exception) {
            Log.w("VoicePlayer", "Could not play the recording", e)
            onDone()
        }
    }

    fun stop() {
        player?.release()
        player = null
    }
}
