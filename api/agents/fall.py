"""Reading her answer after a possible fall. Fixed rules, no model.

A fall is the one moment that should not wait for a model or depend on one. Silence, or anything
that is not clearly "I'm fine", counts as needing someone. What Suraksha says is in replies.json;
who is told is in emergency.py.
"""

from __future__ import annotations

import re

#: She said she can get up, or that she is fine. Checked second, so a negation wins.
_OKAY = re.compile(
    r"हाँ|हां|ठीक|ठिक|उठ (सकती|सकता|गई|गयी|रही)|खड़ी हो|मैं ठीक|कोई बात नहीं"
    r"|ಹೌದು|ಸರಿ|ಚೆನ್ನಾಗಿ|ಏಳಬಲ್ಲೆ|ಪರವಾಗಿಲ್ಲ"
    r"|\b(haan|han|theek|thik|sahi|uth\s*(sakti|gayi|gai)|ok|okay|fine|yes|yeah|alright|all right)\b"
    r"|\bi (can|could) get up\b|\bi'?m (ok|okay|fine|alright)\b",
    re.IGNORECASE,
)

#: She cannot get up, or she is hurt. Checked first: "उठ नहीं पा रही" contains "उठ".
_NOT_OKAY = re.compile(
    r"नहीं|नही|ना\b|उठ नहीं|नहीं उठ|गिर (गई|गयी)|दर्द|चोट|मदद|बचाओ|हिल नहीं|पैर|कमर"
    r"|ಆಗ್ತಿಲ್ಲ|ಆಗುತ್ತಿಲ್ಲ|ಇಲ್ಲ(?!ಿ)|ನೋವು|ಬಿದ್ದ|ಸಹಾಯ|ಪೆಟ್ಟು"
    r"|\b(nahi|nahin|na|nai|illa)\b|\b(can'?t|cannot|can not|unable|help|hurt|pain|stuck|fell)\b"
    r"|\bi (can'?t|cannot) get up\b",
    re.IGNORECASE,
)


def reads_as_okay(text: str) -> bool:
    """Whether her answer means she can get up.

    Silence is not reassurance, and neither is a sentence this cannot read: after a fall, anything
    that is not clearly "I'm fine" is treated as needing someone there.
    """
    words = (text or "").strip()
    if not words:
        return False
    if _NOT_OKAY.search(words):
        return False
    return bool(_OKAY.search(words))
