"""A possible fall, and the card the person on their way needs.

Nothing here waits for a model. The fall question and the reading of her answer are Suraksha's
fixed rules (agents/fall.py), and the card shows only facts a family member confirmed beforehand.
Param 2 is used once, earlier and calmly: to suggest which memories might be those facts.
"""

from __future__ import annotations

from datetime import timedelta
from typing import Any, Literal

import family
import medicines
import replies
from agents import fall
from core import clock
from core.errors import Conflict, Forbidden, NotFound
from memory import recall, store
from policy import consent
from proactive import channel
from store.repo import get_repo

Field = Literal["spare_key", "allergies", "doctor"]
QUESTIONS: dict[str, str] = {
    "spare_key": "Who has the spare key to the house?",
    "allergies": "Which medicine is she allergic to?",
    "doctor": "Who is her doctor and where is the clinic?",
}
TOPIC = {"spare_key": "safety", "allergies": "health", "doctor": "health"}
ANSWER_WINDOW_MIN = 2
NUMBER = "112"


# ---- beforehand: preparing the card --------------------------------------------------------


async def suggest(parent_id: str, principal: store.Principal) -> dict[str, Any]:
    """Candidates only. Nothing reaches the card until a person confirms it."""
    visible = store.visible_to(parent_id, principal)
    out = {}
    for field, question in QUESTIONS.items():
        found = await recall.recall(question, visible, purpose="emergency.facts")
        close = [m for m in found.matches if m.score >= found.cutoffs.maybe][:3]
        out[field] = [{**family.show(parent_id, m.memory), "score": round(m.score, 3)} for m in close]
    return out


def confirm(parent_id: str, field: str, memory_id: str | None, principal: store.Principal) -> dict[str, Any]:
    if field not in QUESTIONS:
        raise ValueError("unknown card line")
    repo = get_repo()
    facts = dict((repo.get_profile(parent_id) or {}).get("card") or {})
    if memory_id is None:
        facts.pop(field, None)
    else:
        if not any(m["id"] == memory_id for m in store.visible_to(parent_id, principal)):
            raise NotFound("That note is no longer here.")
        facts[field] = {"memory_id": memory_id, "confirmed_by": principal[1], "confirmed_at": clock.iso(clock.now())}
    repo.update_profile(parent_id, card=facts)
    return facts


def card(parent_id: str, principal: store.Principal) -> dict[str, Any]:
    """What one viewer may see. A missing fact says so; it is never guessed."""
    repo = get_repo()
    profile = repo.get_profile(parent_id) or {}
    emergency = profile.get("emergency") or {}
    critical = emergency.get("status") == "family_told"

    def allowed(topic: str) -> bool:
        if principal[0] == "Parent":
            return True
        return consent.authorize(
            parent_id,
            principal=principal,
            action="read_alerts",
            topic=topic,
            requested_by="Suraksha::emergency",
            context={"severity": "critical" if critical else "none"},
            summary="Open the emergency card",
            audit_dedupe_key=f"card#{principal[1]}#{topic}#{emergency.get('at', 'calm')}",
        ).allowed

    if not allowed("safety"):
        raise Forbidden("This card is for her family.")
    lines = []
    for field in QUESTIONS:
        fact = (profile.get("card") or {}).get(field)
        memory = repo.get_memory(parent_id, fact["memory_id"]) if fact else None
        if memory and memory.get("status") != "active":
            memory = None
        if not allowed(TOPIC[field]):
            lines.append({"field": field, "status": "private"})
        elif memory is None:
            lines.append({"field": field, "status": "not_recorded"})
        else:
            lines.append({"field": field, "status": "confirmed", **fact, "memory": family.show(parent_id, memory)})
    return {
        "emergency": emergency or None,
        "lines": lines,
        "medicines": medicines.today(parent_id) if allowed("health") else None,
        "address": profile.get("address") if allowed("location") else None,
        "number": NUMBER,
    }


# ---- the moment itself ---------------------------------------------------------------------


async def possible_fall(parent_id: str, *, language: str, source: str) -> dict[str, Any]:
    repo = get_repo()
    current = (repo.get_profile(parent_id) or {}).get("emergency") or {}
    if current.get("status") == "family_told":  # already on their way: don't start over
        return replies.say(parent_id, "fall_family", language, family.first_child(parent_id))
    if current.get("status") != "asking":
        now = clock.iso(clock.now())
        repo.update_profile(parent_id, emergency={"status": "asking", "at": now, "source": source, "language": language})
    return replies.say(parent_id, "fall_ask", language)


async def answer(parent_id: str, text: str, *, language: str) -> dict[str, Any]:
    """Silence, or anything that is not clearly "I'm fine", brings family in."""
    if fall.reads_as_okay(text):
        return okay(parent_id, language=language)
    return await tell_family(parent_id, language=language, reason="she said she needs help" if text else "she did not answer")


def okay(parent_id: str, *, language: str) -> dict[str, Any]:
    get_repo().update_profile(parent_id, emergency={"status": "okay", "at": clock.iso(clock.now())})
    return replies.say(parent_id, "fall_ok", language)


async def tell_family(parent_id: str, *, language: str, reason: str) -> dict[str, Any]:
    repo = get_repo()
    profile = repo.get_profile(parent_id) or {}
    started = (profile.get("emergency") or {}).get("at") or clock.iso(clock.now())
    repo.update_profile(parent_id, emergency={"status": "family_told", "at": started, "reason": reason})
    name = profile.get("name", "Amma")
    body = f"{name} may have fallen and {reason}. Open the emergency card."
    for child in family.children(parent_id):
        decision = consent.authorize(
            parent_id,
            principal=("Family", child["id"]),
            action="notify_member",
            topic="safety",
            requested_by="Suraksha::emergency",
            context={"severity": "critical"},
            summary=f"Tell {child['name']} that {name} may need help",
        )
        if decision.allowed:
            await channel.post(
                parent_id,
                audience=child["id"],
                kind="emergency",
                title=f"{name} may need help now",
                body=body,
                related_id=f"emergency#{started}#{child['id']}",
                reach=channel.Reach(text=body, call=body),
            )
    return replies.say(parent_id, "fall_family", language, family.first_child(parent_id))


async def resolve(parent_id: str, who: str) -> None:
    emergency = (get_repo().get_profile(parent_id) or {}).get("emergency") or {}
    if emergency.get("status") != "family_told":
        raise Conflict("There is nothing open to close.")
    get_repo().update_profile(parent_id, emergency={"status": "closed", "at": clock.iso(clock.now()), "by": who})


async def sweep(parent_id: str) -> None:
    """No answer within two minutes counts as needing someone."""
    emergency = (get_repo().get_profile(parent_id) or {}).get("emergency") or {}
    if emergency.get("status") != "asking":
        return
    if clock.now() - clock.parse_iso(emergency["at"]) >= timedelta(minutes=ANSWER_WINDOW_MIN):
        await tell_family(parent_id, language=emergency.get("language", "hi-IN"), reason="she did not answer")
