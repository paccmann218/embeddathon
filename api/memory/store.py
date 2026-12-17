"""Long-term memory: things Amma, her family and her helper have said, in their own words.

A memory is never rewritten, translated or summarised. Each has one owner and one audience:
  hers    only Amma can find it
  shared  written to be shared (a family answer, a helper's care note), still subject to her rules
"""

from __future__ import annotations

import re
from typing import Any, Literal

from core import clock
from core.errors import Forbidden, NotFound
from core.ids import new_id
from param2.client import clean, get_client
from policy import consent
from store.repo import get_repo

Visibility = Literal["hers", "shared"]
Principal = tuple[str, str]  # ("Parent", id) | ("Family", "rahul") | ("Helper", "lakshmi")
MAX_TEXT = 500
#: "I" and "my" in English, Hindi and Kannada. Kannada often drops the pronoun, so verb endings count too.
FIRST_PERSON = re.compile(
    r"\b(?:i|i['’](?:m|ll|ve)|my|me)\b"
    r"|(?<![\u0900-\u097f])(?:मैं|मैंने|मुझे|मेरा|मेरी|मेरे)(?![\u0900-\u097f])"
    r"|(?<![\u0c80-\u0cff])(?:ನಾನು|ನನ್ನ|ನನಗೆ)(?![\u0c80-\u0cff])|(?:ತ್ತೇನೆ|ದ್ದೇನೆ)(?![\u0c80-\u0cff])",
    re.IGNORECASE,
)


async def remember(
    parent_id: str,
    text: str,
    *,
    said_by: str,
    said_by_name: str,
    visibility: Visibility,
    language: str,
    source: str,
    category: str = "other",
    care_id: str | None = None,
    voice_note_id: str | None = None,
    answers: str | None = None,
    created_at: str | None = None,
) -> dict[str, Any]:
    text = clean(text)
    if not 2 <= len(text) <= MAX_TEXT:
        raise ValueError(f"a memory needs 2 to {MAX_TEXT} characters")
    memory = {
        "id": new_id(),
        "text": text,
        "language": language,
        "said_by": said_by,
        "said_by_name": said_by_name,
        "visibility": visibility,
        "category": category,
        "source": source,
        "care_id": care_id,
        "voice_note_id": voice_note_id,
        "answers": clean(answers) if answers else None,
        "status": "active",
        "created_at": created_at or clock.iso(clock.now()),
    }
    # Before saving: a memory that could not be turned into a vector could never be found again.
    await get_client().embed([meaning(memory)], purpose="memory.store")
    get_repo().put_memory(parent_id, memory)
    return memory


def meaning(memory: dict[str, Any]) -> str:
    """The words Param 2 reads for this memory. Only the note itself is ever shown.

    - People answer briefly ("in the second drawer"), which on its own says nothing about the gas
      book, so an answer is read together with the question it answers.
    - "I will come on Saturday" doesn't say who, so a first-person note from anyone but Amma is read
      with that person's name. She is usually the one asking, so "my" already means her.
    """
    text = memory["text"]
    if memory["said_by"] != "parent" and FIRST_PERSON.search(text):
        text = f"{memory['said_by_name']}: {text}"
    return f"{memory['answers']} {text}" if memory.get("answers") else text


def visible_to(parent_id: str, principal: Principal) -> list[dict[str, Any]]:
    """What this person may search. Amma sees everything; others see shared notes her rules allow."""
    rows = get_repo().list_memories(parent_id)
    kind, who = principal
    if kind == "Parent":
        return rows
    shared = [m for m in rows if m["visibility"] == "shared"]

    def allowed(topic: str, action: str) -> bool:
        return consent.authorize(
            parent_id,
            principal=principal,
            action=action,
            topic=topic,
            requested_by=f"{kind}::{who}",
            summary="Look through shared notes",
            audit_dedupe_key=f"{kind}#{who}#{topic}#{action}#{clock.local_date()}",
        ).allowed

    if not allowed("shared_memory", "read_memory"):
        return []
    # A helper may always re-read her own notes; health notes reach family only if Amma allows it.
    if kind == "Family" and not allowed("health", "read_day_log"):
        shared = [m for m in shared if m["category"] != "health"]
    return shared


def newest_first(memories: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(memories, key=lambda m: m.get("created_at", ""), reverse=True)


def forget(parent_id: str, memory_id: str, *, principal: Principal) -> dict[str, Any]:
    """Delete the words and their vector. Amma can forget anything; others only what they wrote."""
    repo = get_repo()
    memory = repo.get_memory(parent_id, memory_id)
    if not memory or memory.get("status") != "active":
        raise NotFound("That is already forgotten.")
    if principal[0] != "Parent" and memory["said_by"] != principal[1]:
        raise Forbidden("Only Amma or the person who wrote this can remove it.")
    get_client().forget_text(memory["text"])
    get_client().forget_text(meaning(memory))
    repo.update_memory(
        parent_id, memory_id, status="forgotten", text="", answers=None, voice_note_id=None, forgotten_at=clock.iso(clock.now())
    )
    return memory
