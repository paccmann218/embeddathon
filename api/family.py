"""Who is who, and how a memory is shown to each of them."""

from __future__ import annotations

from typing import Any

from care import notes
from core import clock
from core.names import display
from memory.store import Principal
from store.repo import get_repo

KINDS = {"child": "Family", "helper": "Helper"}


def principal(parent_id: str, who: str) -> Principal:
    if who == "parent":
        return ("Parent", parent_id)
    member = get_repo().get_member(parent_id, who)
    return (KINDS[member["role"]], who) if member else ("Family", "unknown")


def children(parent_id: str) -> list[dict[str, Any]]:
    rows = [m for m in get_repo().list_members(parent_id) if m.get("role") == "child"]
    return sorted(rows, key=lambda m: int(m.get("order", 99)))


def first_child(parent_id: str) -> dict[str, Any]:
    return children(parent_id)[0]


def named_in(parent_id: str, text: str) -> dict[str, Any]:
    """The child she named, in any of the three scripts; otherwise whoever is first in her list."""
    words = text.casefold()
    for member in children(parent_id):
        if any(str(member.get(k, "")).casefold() in words for k in ("name", "name_hi", "name_kn") if member.get(k)):
            return member
    return first_child(parent_id)


def show(parent_id: str, memory: dict[str, Any]) -> dict[str, Any]:
    repo = get_repo()
    speaker = repo.get_profile(parent_id) if memory["said_by"] == "parent" else repo.get_member(parent_id, memory["said_by"])
    return {
        "id": memory["id"],
        "text": memory["text"],
        "language": memory["language"],
        "in_languages": notes.in_languages(memory.get("care_id")),
        "said_by": memory["said_by"],
        "said_by_names": {lang: display(speaker, lang, memory["said_by_name"]) for lang in notes.LANGUAGES},
        "visibility": memory["visibility"],
        "category": memory["category"],
        "voice_note_id": memory.get("voice_note_id"),
        "created_at": memory["created_at"],
        "date": clock.local_date(clock.parse_iso(memory["created_at"])),
    }
