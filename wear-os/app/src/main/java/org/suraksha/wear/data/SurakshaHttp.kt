package org.suraksha.wear.data

import android.content.Context
import android.util.Log
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import org.suraksha.wear.BuildConfig
import java.io.File
import java.util.concurrent.TimeUnit

/**
 * The same API as her tablet. The watch sends text and gets text back, plus the recordings her family
 * made. It sends no audio, and there is no model here: the server calls Param 2 and nothing else.
 */
class SurakshaHttp(private val context: Context, private val language: String) {
    private val prefs = context.getSharedPreferences("suraksha", Context.MODE_PRIVATE)
    private val http = OkHttpClient.Builder()
        .connectTimeout(8, TimeUnit.SECONDS)
        .readTimeout(45, TimeUnit.SECONDS) // the model's server can be slow when it is busy
        .build()

    private var home: String?
        get() = prefs.getString("home", null)
        set(value) = prefs.edit().putString("home", value).apply()

    val paired: Boolean get() = home != null

    /** Joins the same home as her tablet, using the six digits shown there. */
    fun pair(code: String): Boolean {
        val body = post("/api/watch/pair", JSONObject().put("code", code)) ?: return false
        home = body.optString("visitor").ifBlank { return false }
        return true
    }

    fun unpair() {
        home = null
    }

    fun say(text: String): JSONObject? = post("/api/say", JSONObject().put("text", text))

    fun askFamily(questionId: String, memberId: String): JSONObject? =
        post("/api/questions/$questionId/ask", JSONObject().put("member_id", memberId))

    fun medicineTaken(id: String): JSONObject? = post("/api/medicines/$id/taken", JSONObject())

    fun fall(): JSONObject? = post("/api/emergency/fall", JSONObject())

    fun okay(): JSONObject? = post("/api/emergency/okay", JSONObject())

    fun help(): JSONObject? = post("/api/emergency/help", JSONObject())

    /** Answers and reminders waiting for her wrist. Each is handed out once. */
    fun messages(): List<JSONObject> {
        val list = call("/api/watch/messages") { it.get() }?.optJSONArray("messages") ?: return emptyList()
        return (0 until list.length()).mapNotNull { list.optJSONObject(it) }
    }

    /** A family member's own recording, saved to play on the wrist. */
    fun voice(noteId: String): File? = try {
        http.newCall(request("/api/voice/$noteId").get().build()).execute().use { res ->
            val bytes = if (res.isSuccessful) res.body?.bytes() else null
            bytes?.let { File(context.cacheDir, "voice").apply { writeBytes(it) } }
        }
    } catch (e: Exception) {
        Log.w(TAG, "voice note failed", e)
        null
    }

    private fun post(path: String, json: JSONObject): JSONObject? =
        call(path) { it.post(json.toString().toRequestBody("application/json".toMediaType())) }

    private fun request(path: String): Request.Builder {
        val builder = Request.Builder()
            .url(BuildConfig.SURAKSHA_API.trimEnd('/') + path)
            .header("X-As", "parent")
            .header("X-Language", language)
        home?.let { builder.header("X-Visitor", it) }
        return builder
    }

    /** Null means it didn't work. Nothing is sent twice: asking family or logging a dose must not repeat. */
    private fun call(path: String, method: (Request.Builder) -> Request.Builder): JSONObject? = try {
        http.newCall(method(request(path)).build()).execute().use { res ->
            val raw = res.body?.string().orEmpty()
            if (res.isSuccessful) {
                JSONObject(raw)
            } else {
                Log.w(TAG, "$path: HTTP ${res.code}")
                if (res.code == 404 && raw.contains("has expired")) unpair()
                null
            }
        }
    } catch (e: Exception) {
        Log.w(TAG, "$path failed", e)
        null
    }

    private companion object {
        const val TAG = "SurakshaHttp"
    }
}
