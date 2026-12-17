"""Questions: the ones nobody has answered, and the ones she keeps asking.

Unanswered  → one family member is asked once; their reply becomes a memory.
Asked again → the same question in other words, three times in a week, earns an offer to pin the
              answer where she can see it. Only she is told. It is a convenience, not a diagnosis.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any

from core import clock
from core.errors import Conflict, Forbidden, NotFound
from core.ids import new_id
from memory import store
from memory.calibration import cutoffs
from param2.client import get_client
from proactive import channel
from store.repo import get_repo

PIN_AFTER = 3
WINDOW_DAYS = 7


async def record(parent_id: str, text: str, *, language: str, answered_by: str | None) -> dict[str, Any]:
    """Log a question she asked and count how often she has asked it this week."""
    repo = get_repo()
    since = clock.iso(clock.now() - timedelta(days=WINDOW_DAYS))
    recent = [q for q in repo.list_questions(parent_id) if q["asked_at"] >= since]
    same = [q for q in recent if answered_by and q.get("memory_id") == answered_by]
    others = [q for q in recent if q not in same]
    if others:
        vectors = await get_client().embed([text, *(q["text"] for q in others)], purpose="questions.repeat")
        close = vectors[1:] @ vectors[0] >= cutoffs().same_question
        same += [q for q, hit in zip(others, close, strict=True) if hit]
    question = {
        "id": new_id(),
        "text": text,
        "language": language,
        "asked_at": clock.iso(clock.now()),
        "memory_id": answered_by,
        "status": "answered" if answered_by else "open",
        "times_this_week": len(same) + 1,
    }
    repo.put_question(parent_id, question)
    waiting = next((q for q in same if q["status"] == "asked_family"), None)
    return {**question, "already_waiting_for": (waiting or {}).get("asked_name")}


def should_offer_pin(parent_id: str, question: dict[str, Any]) -> bool:
    if question["times_this_week"] < PIN_AFTER or not question.get("memory_id"):
        return False
    pinned = (get_repo().get_profile(parent_id) or {}).get("pinned") or []
    return question["memory_id"] not in pinned


async def ask_family(parent_id: str, question_id: str, member_id: str) -> dict[str, Any]:
    """Only after she says yes: this shares the words of her question with one person."""
    repo = get_repo()
    question = repo.get_question(parent_id, question_id)
    member = repo.get_member(parent_id, member_id)
    if not question:
        raise NotFound("That question is no longer here.")
    if not member or member.get("role") != "child":
        raise NotFound("I don't know that family member.")
    if question["status"] != "open":
        raise Conflict("Somebody has already been asked.")
    question = repo.update_question(
        parent_id, question_id, status="asked_family", asked_member=member_id, asked_name=member["name"]
    )
    name = (repo.get_profile(parent_id) or {}).get("name", "Amma")
    body = f"{name} asked: “{question['text']}”. Answer once, in any language, and Suraksha will remember."
    await channel.post(
        parent_id,
        audience=member_id,
        kind="memory_question",
        title=f"{name} has a question",
        body=body,
        related_id=f"question#{question_id}",
        data={"question_id": question_id},
        reach=channel.Reach(text=body),
    )
    return question


async def answer(
    parent_id: str, question_id: str, *, member: dict[str, Any], text: str, language: str, voice_note_id: str | None
) -> dict[str, Any]:
    repo = get_repo()
    question = repo.get_question(parent_id, question_id)
    if not question:
        raise NotFound("That question is no longer here.")
    if question.get("asked_member") != member["id"]:
        raise Forbidden("This question was for someone else.")
    if question["status"] != "asked_family":
        raise Conflict("This question already has an answer.")
    memory = await store.remember(
        parent_id,
        text,
        said_by=member["id"],
        said_by_name=member["name"],
        visibility="shared",
        language=language,
        source="family_answer",
        voice_note_id=voice_note_id,
        answers=question["text"],
    )
    repo.update_question(parent_id, question_id, status="answered", memory_id=memory["id"])
    await channel.post(
        parent_id,
        audience="parent",
        kind="memory_answer",
        title=f"{member['name']} answered",
        body=memory["text"],
        related_id=f"answer#{question_id}",
        data={"question_id": question_id, "memory_id": memory["id"], "voice_note_id": voice_note_id},
        watch=True,
    )
    return memory


def waiting_for(parent_id: str, member_id: str) -> list[dict[str, Any]]:
    return [
        q for q in get_repo().list_questions(parent_id) if q["status"] == "asked_family" and q.get("asked_member") == member_id
    ]
