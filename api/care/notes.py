"""Care notes across languages without generating a translation.

The helper writes in her own words. Param 2 finds the closest sentences in a small set that exists
in Hindi, Kannada and English; she taps the right one, and everyone reads that sentence in their
own language. Similar vectors can hide a "not", so a sentence and its opposite are always offered
together. If nothing fits, her own words are kept and shown as written.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from memory.calibration import cutoffs
from param2.client import get_client

PATH = Path(__file__).resolve().parent.parent / "data" / "care_sentences.json"
LANGUAGES = ("hi-IN", "kn-IN", "en-IN")
SUGGESTIONS = 3


@lru_cache(maxsize=1)
def _file() -> dict[str, Any]:
    return json.loads(PATH.read_text(encoding="utf-8"))


def sentences() -> list[dict[str, Any]]:
    return _file()["sentences"]


def checked_by() -> dict[str, str | None]:
    return _file()["checked_by"]


def get(care_id: str | None) -> dict[str, Any] | None:
    return next((s for s in sentences() if s["id"] == care_id), None) if care_id else None


def in_languages(care_id: str | None) -> dict[str, str] | None:
    sentence = get(care_id)
    return {lang: sentence[lang] for lang in LANGUAGES} if sentence else None


def with_opposites(ranked: list[tuple[dict[str, Any], float]], limit: int = SUGGESTIONS) -> list[dict[str, Any]]:
    """Best first, each directly followed by its opposite."""
    out: dict[str, dict[str, Any]] = {}
    scores = {s["id"]: score for s, score in ranked}
    for sentence, score in ranked[:limit]:
        for one in (sentence, get(sentence["opposite"])):
            if one and one["id"] not in out:
                out[one["id"]] = {**one, "score": round(scores.get(one["id"], score), 3)}
    return list(out.values())


async def suggest(text: str) -> dict[str, Any]:
    client = get_client()
    rows = sentences()
    flat = [(s, s[lang]) for s in rows for lang in LANGUAGES]
    vectors = await client.embed([t for _, t in flat], purpose="care.sentences")
    vec = (await client.embed([text], purpose="care.note"))[0]
    best: dict[str, float] = {}
    for (sentence, _), score in zip(flat, vectors @ vec, strict=True):
        best[sentence["id"]] = max(best.get(sentence["id"], -1.0), float(score))
    ranked = sorted(((s, best[s["id"]]) for s in rows), key=lambda p: p[1], reverse=True)
    close = [p for p in ranked if p[1] >= cutoffs().care]
    return {
        "suggestions": with_opposites(close),
        "best_score": round(ranked[0][1], 3),
        "cutoff": cutoffs().care,
        "nothing_fits": not close,
    }
