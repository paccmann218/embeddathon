"""Everything Suraksha can say. Fixed sentences in three languages; nothing is generated."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from core.names import display
from store.repo import get_repo

PATH = Path(__file__).resolve().parent / "data" / "replies.json"
LANGUAGES = ("hi-IN", "kn-IN", "en-IN")


@lru_cache(maxsize=1)
def _file() -> dict[str, Any]:
    return json.loads(PATH.read_text(encoding="utf-8"))


def language_or(value: str | None, fallback: str = "hi-IN") -> str:
    return value if value in LANGUAGES else fallback


def say(parent_id: str, key: str, language: str, member: dict[str, Any] | None = None) -> dict[str, Any]:
    profile = get_repo().get_profile(parent_id) or {}
    text = _file()["replies"][key][language].format(
        name=display(member, language, "family"), me=display(profile, language, "Amma")
    )
    return {"key": key, "language": language, "text": text}
