package org.suraksha.wear.ui

import java.util.Locale

/** The watch's own few words, in the language the watch is set to. Drafted by AI, for people to check. */
enum class Words(private val hi: String, private val kn: String, private val en: String) {
    QUIET("मैं यहीं हूँ", "ನಾನು ಇಲ್ಲೇ ಇದ್ದೇನೆ", "I'm here"),
    TALK("बोलिए", "ಮಾತನಾಡಿ", "Talk"),
    THINKING("ढूँढ रही हूँ…", "ಹುಡುಕುತ್ತಿದ್ದೇನೆ…", "Looking…"),
    OKAY("मैं ठीक हूँ", "ನಾನು ಚೆನ್ನಾಗಿದ್ದೇನೆ", "I'm okay"),
    HELP("मदद बुलाइए", "ಸಹಾಯ ಕರೆಯಿರಿ", "Get help"),
    FALL("गिरने का अभ्यास", "ಬೀಳುವ ಅಭ್ಯಾಸ", "Practise a fall"),
    YES("हाँ", "ಹೌದು", "Yes"),
    NO("नहीं", "ಬೇಡ", "No"),
    HEAR("आवाज़ सुनिए", "ಧ್ವನಿ ಕೇಳಿ", "Hear it"),
    READ("पढ़िए", "ಓದಿ", "Read"),
    ON_TABLET("टैबलेट पर देखिए", "ಟ್ಯಾಬ್ಲೆಟ್‌ನಲ್ಲಿ ನೋಡಿ", "See the tablet"),
    FAILED("बात नहीं हो पाई, फिर बोलिए", "ಸಂಪರ್ಕ ಆಗಲಿಲ್ಲ, ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ", "That didn't go through"),
    PAIR("टैबलेट का कोड डालिए", "ಟ್ಯಾಬ್ಲೆಟ್ ಕೋಡ್ ಹಾಕಿ", "Enter the tablet's code"),
    WRONG_CODE("कोड सही नहीं है", "ಕೋಡ್ ಸರಿಯಿಲ್ಲ", "That code didn't work"),
    ARMED("गिरने पर नज़र है", "ಬಿದ್ದರೆ ಗೊತ್ತಾಗುತ್ತದೆ", "Watching for a fall"),
    ;

    val text: String
        get() = when (language) {
            "kn-IN" -> kn
            "en-IN" -> en
            else -> hi
        }

    companion object {
        val language: String
            get() = when (Locale.getDefault().language) {
                "kn" -> "kn-IN"
                "en" -> "en-IN"
                else -> "hi-IN"
            }
    }
}
