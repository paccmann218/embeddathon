"""One thing Amma says, and what Suraksha does about it.

Order matters: an open fall question first (fixed rules), then Param 2 works out what kind of
request it is, then plain code acts. Anything that changes her medicine log, or sends her words to
someone, waits for her tap.
"""

from __future__ import annotations

import asyncio
from typing import Any

import emergency
import family
import medicines
import replies
from core.errors import NotFound
from memory import questions, recall, store
from store.repo import get_repo
from understand import intents


async def on_text(parent_id: str, text: str, *, language: str) -> dict[str, Any]:
    profile = get_repo().get_profile(parent_id) or {}
    if (profile.get("emergency") or {}).get("status") == "asking":
        return _out(await emergency.answer(parent_id, text, language=language))

    # Most of what she says is a question, so fetch both vectors at once: one wait instead of two.
    understood, _ = await asyncio.gather(intents.understand(text), recall.prepare(text))
    result = await _act(parent_id, text, understood.intent, language)
    result["understood"] = understood.as_dict()
    result["maybe_help"] = understood.maybe_help
    return result


async def _act(parent_id: str, text: str, intent: str | None, language: str) -> dict[str, Any]:
    child = family.first_child(parent_id)
    if intent == "ask_memory":
        return await ask(parent_id, text, language=language)
    if intent == "remember":
        return await remember(parent_id, text, language=language)
    if intent in ("medicine_question", "medicine_taken", "medicine_not_taken"):
        return _medicine(parent_id, intent, language)
    if intent == "dose_question":
        return _out(replies.say(parent_id, "dose", language, child))
    if intent == "tell_family":
        child = family.named_in(parent_id, text)
        offer = {"kind": "send_message", "member_id": child["id"], "text": text}
        return _out(replies.say(parent_id, "tell_family", language, child), offer=offer)
    if intent == "need_help":
        return _out(replies.say(parent_id, "help", language, child), offer={"kind": "call_for_help"})
    if intent == "forget":
        return _out(replies.say(parent_id, "forget", language), offer={"kind": "open_memories"})
    if intent == "greeting":
        return _out(replies.say(parent_id, "greeting", language))
    return _out(replies.say(parent_id, "which", language), offer={"kind": "ask_or_remember", "text": text})


async def ask(parent_id: str, text: str, *, language: str) -> dict[str, Any]:
    """Her question, answered with somebody's own words or an honest "nobody has told me"."""
    found = await recall.recall(text, store.visible_to(parent_id, ("Parent", parent_id)))
    best = found.best.memory if found.best else None
    question = await questions.record(parent_id, text, language=language, answered_by=best["id"] if best else None)
    extra: dict[str, Any] = {"why": found.why(), "question_id": question["id"]}

    if best:
        speaker = None if best["said_by"] == "parent" else get_repo().get_member(parent_id, best["said_by"])
        key = "found_self" if best["said_by"] == "parent" else "found"
        if questions.should_offer_pin(parent_id, question):
            extra["offer"] = {"kind": "pin", "memory_id": best["id"], "reply": replies.say(parent_id, "pin_offer", language)}
        return _out(replies.say(parent_id, key, language, speaker), memory=family.show(parent_id, best), **extra)

    if question["already_waiting_for"]:
        waiting = next(m for m in family.children(parent_id) if m["name"] == question["already_waiting_for"])
        return _out(replies.say(parent_id, "asked", language, waiting), **extra)

    child = family.first_child(parent_id)
    extra["offer"] = {"kind": "ask_family", "question_id": question["id"], "member_id": child["id"]}
    if found.status == "unsure":
        close = [m for m in found.matches if m.score >= found.cutoffs.maybe][:3]
        return _out(
            replies.say(parent_id, "unsure", language), options=[family.show(parent_id, m.memory) for m in close], **extra
        )
    return _out(replies.say(parent_id, "unknown", language, child), **extra)


def choose(parent_id: str, question_id: str, memory_id: str) -> dict[str, Any]:
    """She picked one of the "is it one of these?" options."""
    repo = get_repo()
    memory = repo.get_memory(parent_id, memory_id)
    if not repo.get_question(parent_id, question_id) or not memory or memory.get("status") != "active":
        raise NotFound("That is no longer here.")
    repo.update_question(parent_id, question_id, status="answered", memory_id=memory_id)
    return family.show(parent_id, memory)


async def remember(parent_id: str, text: str, *, language: str, shared: bool = False) -> dict[str, Any]:
    name = (get_repo().get_profile(parent_id) or {}).get("name", "Amma")
    memory = await store.remember(
        parent_id,
        text,
        said_by="parent",
        said_by_name=name,
        visibility="shared" if shared else "hers",
        language=language,
        source="amma",
    )
    return _out(replies.say(parent_id, "remembered", language), memory=family.show(parent_id, memory))


def _medicine(parent_id: str, intent: str, language: str) -> dict[str, Any]:
    rows = medicines.today(parent_id)
    left = [r for r in rows if not r["taken"]]
    if not rows:
        return _out(replies.say(parent_id, "medicine_none", language))
    if intent == "medicine_question":
        return _out(replies.say(parent_id, "medicine_log", language), medicines=rows)
    if not left:
        return _out(replies.say(parent_id, "medicine_all_done", language), medicines=rows)
    key = "medicine_confirm" if intent == "medicine_taken" else "medicine_not_taken"
    return _out(replies.say(parent_id, key, language), medicines=left, offer={"kind": "confirm_medicine"})


def _out(reply: dict[str, Any], **extra: Any) -> dict[str, Any]:
    return {"reply": reply, **extra}
