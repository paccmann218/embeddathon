"""Names render in the script of the language being spoken."""

from __future__ import annotations

from typing import Any


def display(person: dict[str, Any] | None, language: str, fallback: str = "") -> str:
    if not person:
        return fallback
    local = person.get({"hi-IN": "name_hi", "kn-IN": "name_kn"}.get(language, ""))
    if local:
        return str(local)
    return str(person.get("name") or fallback)
