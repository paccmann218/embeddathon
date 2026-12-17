"""Suraksha Yaad API.

Headers: `X-Visitor` is the private demo copy, `X-As` is who is holding the device
(parent, rahul, priya or lakshmi). There is no sign-in, because every visitor has their own copy.
"""

from __future__ import annotations

import asyncio
import contextlib
import os
from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Annotated, Any

from fastapi import Depends, FastAPI, Header, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

import emergency
import family
import medicines
import pairing
import replies
import turn
import visitors
import voice_notes
from care import notes, visit_sheet
from config import CORS_ORIGINS, MAX_TEXT_CHARS
from core import clock
from core.errors import Forbidden, NotFound, SurakshaError
from core.log import log
from memory import questions, recall, store
from memory.calibration import cutoffs
from notify import push
from param2.client import get_client
from param2.purposes import PURPOSES
from policy import consent
from proactive import channel, reminders
from store.repo import get_repo
from understand import intents

SWEEP_S = 15


async def _sweeper() -> None:
    while True:
        await asyncio.sleep(SWEEP_S)
        try:
            now = clock.now()
            await reminders.fire_due(now)
            await reminders.fire_followups(now)
            for visitor in visitors.ids():
                await emergency.sweep(visitor)
        except Exception as exc:  # one bad row must not stop everyone's reminders
            log("sweep_failed", error=repr(exc))


async def _warm_up() -> None:
    """Fetch the fixed example sentences once, so the first visitor doesn't wait for them."""
    client = get_client()
    if not client.connected:
        return
    try:
        await client.embed([s for group in intents.examples().values() for s in group], purpose="intent.examples")
        await client.embed([s[lang] for s in notes.sentences() for lang in notes.LANGUAGES], purpose="care.sentences")
        await client.embed([d for group in visit_sheet.topics().values() for d in group], purpose="visit.topics")
    except SurakshaError as exc:  # the first real request will report it properly
        log("warm_up_failed", detail=exc.detail)


@contextlib.asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    with contextlib.ExitStack() as stack:
        if os.getenv("SURAKSHA_IN_MEMORY", "1") == "1":
            from moto import mock_aws

            import table

            for key in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
                os.environ[key] = "in-memory"
            stack.enter_context(mock_aws())
            table.create()
        tasks = [asyncio.create_task(_sweeper()), asyncio.create_task(_warm_up())]
        try:
            yield
        finally:
            for task in tasks:
                task.cancel()
            await get_client().aclose()


app = FastAPI(title="Suraksha Yaad", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"])


@app.exception_handler(SurakshaError)
async def _known(_: Request, exc: SurakshaError) -> JSONResponse:
    log("request_refused", code=exc.code, detail=exc.detail)
    return JSONResponse({"error": exc.code, "message": str(exc)}, status_code=exc.status)


@app.exception_handler(ValueError)
async def _bad_input(_: Request, exc: ValueError) -> JSONResponse:
    return JSONResponse({"error": "bad_input", "message": str(exc)}, status_code=422)


# ---- who is asking --------------------------------------------------------------------------


@dataclass(frozen=True)
class Who:
    visitor: str
    id: str  # parent | rahul | priya | lakshmi
    principal: store.Principal
    language: str

    @property
    def member(self) -> dict[str, Any]:
        member = get_repo().get_member(self.visitor, self.id)
        if not member:
            raise Forbidden("I don't know who this is.")
        return member


def current(
    x_visitor: Annotated[str | None, Header()] = None,
    x_as: Annotated[str, Header()] = "parent",
    x_language: Annotated[str | None, Header()] = None,
) -> Who:
    visitor = visitors.check(x_visitor)
    principal = family.principal(visitor, x_as)
    if principal == ("Family", "unknown"):
        raise Forbidden("I don't know who this is.")
    return Who(visitor, x_as, principal, replies.language_or(x_language))


def amma(who: Annotated[Who, Depends(current)]) -> Who:
    if who.id != "parent":
        raise Forbidden("Only Amma's own device can do this.")
    return who


def relative(who: Annotated[Who, Depends(current)]) -> Who:
    if who.principal[0] != "Family":
        raise Forbidden("This is for her family.")
    return who


Anyone = Annotated[Who, Depends(current)]
Amma = Annotated[Who, Depends(amma)]
Relative = Annotated[Who, Depends(relative)]


class TextIn(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_TEXT_CHARS)


class RememberIn(TextIn):
    shared: bool = False


class AnswerIn(TextIn):
    audio_base64: str | None = None
    mime_type: str | None = None


class MemberIn(BaseModel):
    member_id: str


class MessageIn(TextIn):
    member_id: str


class ChooseIn(BaseModel):
    memory_id: str


class PinIn(BaseModel):
    memory_id: str
    on: bool = True


class CareIn(BaseModel):
    care_id: str | None = None
    text: str | None = Field(default=None, max_length=MAX_TEXT_CHARS)


class CardIn(BaseModel):
    field: str
    memory_id: str | None = None


class PairIn(BaseModel):
    code: str = Field(pattern=r"^\d{6}$")


class RuleIn(BaseModel):
    audience: str = "all_children"
    topic: str = Field(pattern="^(routine|mood|health|location|all)$")


# ---- demo -----------------------------------------------------------------------------------


@app.get("/health")
def health() -> dict[str, Any]:
    client = get_client()
    return {
        "ok": True,
        "param2_connected": client.connected,
        "backend": client.backend,
        "cutoffs": cutoffs().as_dict(),
        "outreach": "practice",
    }


@app.post("/demo/start")
async def demo_start() -> dict[str, str]:
    return {"visitor": await visitors.start()}


@app.post("/demo/reset")
async def demo_reset(who: Anyone) -> dict[str, bool]:
    await visitors.reset(who.visitor)
    return {"ok": True}


# ---- Amma -----------------------------------------------------------------------------------


@app.get("/state")
def state(who: Anyone) -> dict[str, Any]:
    """Everything one person's screen needs."""
    repo = get_repo()
    profile = repo.get_profile(who.visitor) or {}
    out: dict[str, Any] = {
        "who": who.id,
        "parent": {k: profile.get(k) for k in ("name", "name_hi", "name_kn")},
        "members": [
            {k: m.get(k) for k in ("id", "name", "name_hi", "name_kn", "relation", "role")}
            for m in repo.list_members(who.visitor)
        ],
        "messages": channel.claim(who.visitor, "parent" if who.id == "parent" else who.id),
        "emergency": profile.get("emergency") if who.principal[0] != "Helper" else None,
    }
    if who.id == "parent":
        by_id = {m["id"]: m for m in repo.list_memories(who.visitor)}
        out["medicines"] = medicines.today(who.visitor)
        out["pinned"] = [family.show(who.visitor, by_id[i]) for i in profile.get("pinned") or [] if i in by_id]
    elif who.principal[0] == "Family":
        out["questions"] = questions.waiting_for(who.visitor, who.id)
    return out


@app.post("/say")
async def say(body: TextIn, who: Amma) -> dict[str, Any]:
    visitors.count_turn(who.visitor)
    return await turn.on_text(who.visitor, body.text, language=who.language)


@app.post("/ask")
async def ask(body: TextIn, who: Anyone) -> dict[str, Any]:
    """Amma's "I'm asking", or a relative's or helper's search through what was shared."""
    visitors.count_turn(who.visitor)
    if who.id == "parent":
        return await turn.ask(who.visitor, body.text, language=who.language)
    found = await recall.recall(body.text, store.visible_to(who.visitor, who.principal))
    if found.status == "unknown":
        return {"reply": replies.say(who.visitor, "unknown_family", who.language), "why": found.why()}
    if found.status == "unsure":
        close = [m for m in found.matches if m.score >= found.cutoffs.maybe][:3]
        shown = [family.show(who.visitor, m.memory) for m in close]
        return {"reply": replies.say(who.visitor, "unsure", who.language), "options": shown, "why": found.why()}
    assert found.best is not None
    return {"memory": family.show(who.visitor, found.best.memory), "why": found.why()}


@app.post("/remember")
async def remember(body: RememberIn, who: Amma) -> dict[str, Any]:
    visitors.count_turn(who.visitor)
    return await turn.remember(who.visitor, body.text, language=who.language, shared=body.shared)


@app.get("/memories")
def memories(who: Anyone) -> list[dict[str, Any]]:
    return [family.show(who.visitor, m) for m in store.newest_first(store.visible_to(who.visitor, who.principal))]


@app.delete("/memories/{memory_id}")
def forget(memory_id: str, who: Anyone) -> dict[str, bool]:
    memory = store.forget(who.visitor, memory_id, principal=who.principal)
    voice_notes.delete(who.visitor, memory.get("voice_note_id"))
    return {"ok": True}


@app.post("/medicines/{reminder_id}/taken")
def taken(reminder_id: str, who: Amma) -> dict[str, Any]:
    if not any(m["id"] == reminder_id for m in medicines.today(who.visitor)):
        raise NotFound("That medicine isn't on today's list.")
    reminders.mark_taken(who.visitor, reminder_id, source="tap")
    return {"reply": replies.say(who.visitor, "medicine_saved", who.language), "medicines": medicines.today(who.visitor)}


@app.post("/pin")
def pin(body: PinIn, who: Amma) -> dict[str, bool]:
    repo = get_repo()
    memory = repo.get_memory(who.visitor, body.memory_id)
    if not memory or memory.get("status") != "active":
        raise NotFound("That note is no longer here.")
    pinned = [i for i in (repo.get_profile(who.visitor) or {}).get("pinned") or [] if i != body.memory_id]
    repo.update_profile(who.visitor, pinned=[body.memory_id, *pinned][:5] if body.on else pinned)
    return {"ok": True}


@app.post("/messages/send")
async def send_message(body: MessageIn, who: Amma) -> dict[str, Any]:
    """Her words, exactly as she wrote them, after she tapped yes."""
    visitors.count_turn(who.visitor)
    member = get_repo().get_member(who.visitor, body.member_id)
    if not member or member.get("role") != "child":
        raise NotFound("I don't know that family member.")
    name = (get_repo().get_profile(who.visitor) or {}).get("name", "Amma")
    await channel.post(
        who.visitor,
        audience=member["id"],
        kind="family_update",
        title=f"A message from {name}",
        body=body.text,
        related_id=f"message#{clock.iso(clock.now())}#{member['id']}",
        reach=channel.Reach(text=body.text),
    )
    return {"reply": replies.say(who.visitor, "sent", who.language, member)}


@app.post("/messages/{message_id}/done")
def message_done(message_id: str, who: Anyone) -> dict[str, bool]:
    message = get_repo().get_message(who.visitor, message_id)
    if not message or message["audience"] != ("parent" if who.id == "parent" else who.id):
        raise NotFound("That message is gone.")
    channel.acknowledge(who.visitor, message_id)
    return {"ok": True}


# ---- questions family can answer --------------------------------------------------------------


@app.post("/questions/{question_id}/ask")
async def ask_family(question_id: str, body: MemberIn, who: Amma) -> dict[str, Any]:
    question = await questions.ask_family(who.visitor, question_id, body.member_id)
    member = get_repo().get_member(who.visitor, question["asked_member"])
    return {"reply": replies.say(who.visitor, "asked", who.language, member)}


@app.post("/questions/{question_id}/choose")
def choose(question_id: str, body: ChooseIn, who: Amma) -> dict[str, Any]:
    return {"memory": turn.choose(who.visitor, question_id, body.memory_id)}


@app.post("/questions/{question_id}/answer")
async def answer(question_id: str, body: AnswerIn, who: Relative) -> dict[str, Any]:
    visitors.count_turn(who.visitor)
    note = voice_notes.save(who.visitor, body.audio_base64, body.mime_type or "") if body.audio_base64 else None
    try:
        memory = await questions.answer(
            who.visitor, question_id, member=who.member, text=body.text, language=who.language, voice_note_id=note
        )
    except Exception:
        voice_notes.delete(who.visitor, note)
        raise
    return {"memory": family.show(who.visitor, memory)}


@app.get("/voice/{note_id}")
def voice(note_id: str, who: Anyone) -> FileResponse:
    if not any(m.get("voice_note_id") == note_id for m in store.visible_to(who.visitor, who.principal)):
        raise NotFound("That recording is gone.")
    path, mime = voice_notes.load(who.visitor, note_id)
    return FileResponse(path, media_type=mime)


# ---- care notes and the visit sheet -------------------------------------------------------------


@app.post("/care/suggest")
async def care_suggest(body: TextIn, who: Anyone) -> dict[str, Any]:
    visitors.count_turn(who.visitor)
    return await notes.suggest(body.text)


@app.post("/care/notes")
async def care_save(body: CareIn, who: Anyone) -> dict[str, Any]:
    """Either a checked sentence she tapped, or her own words kept exactly as written."""
    visitors.count_turn(who.visitor)
    sentence = notes.get(body.care_id)
    if body.care_id and not sentence:
        raise NotFound("I don't have that sentence.")
    text = sentence[who.language] if sentence else (body.text or "")
    writer = {"id": "parent", "name": "Amma"} if who.id == "parent" else who.member
    memory = await store.remember(
        who.visitor,
        text,
        said_by=writer["id"],
        said_by_name=writer["name"],
        visibility="shared",
        language=who.language,
        source="care_note",
        category="other" if sentence and sentence["topic"] == "home" else "health",
        care_id=body.care_id,
    )
    return {"memory": family.show(who.visitor, memory)}


@app.get("/visit-sheet")
async def sheet(who: Anyone) -> dict[str, Any]:
    return await visit_sheet.build(who.visitor, who.principal)


# ---- her watch ----------------------------------------------------------------------------------


@app.post("/watch/code")
def watch_code(who: Amma) -> dict[str, str]:
    return {"code": pairing.code_for(who.visitor)}


@app.post("/watch/pair")
def watch_pair(body: PairIn) -> dict[str, str]:
    return {"visitor": pairing.redeem(body.code)}


@app.get("/watch/messages")
def watch_messages(who: Amma) -> dict[str, Any]:
    return {"messages": channel.claim(who.visitor, channel.PARENT_WATCH)}


# ---- emergency --------------------------------------------------------------------------------


@app.post("/emergency/fall")
async def fall(who: Amma) -> dict[str, Any]:
    return {"reply": await emergency.possible_fall(who.visitor, language=who.language, source="demo_button")}


@app.post("/emergency/okay")
def okay(who: Amma) -> dict[str, Any]:
    return {"reply": emergency.okay(who.visitor, language=who.language)}


@app.post("/emergency/help")
async def call_for_help(who: Amma) -> dict[str, Any]:
    return {"reply": await emergency.tell_family(who.visitor, language=who.language, reason="she asked for help")}


@app.post("/emergency/close")
async def close(who: Relative) -> dict[str, bool]:
    await emergency.resolve(who.visitor, who.id)
    return {"ok": True}


@app.get("/emergency/card")
def card(who: Anyone) -> dict[str, Any]:
    return emergency.card(who.visitor, who.principal)


@app.get("/emergency/suggestions")
async def card_suggestions(who: Relative) -> dict[str, Any]:
    visitors.count_turn(who.visitor)
    return await emergency.suggest(who.visitor, who.principal)


@app.post("/emergency/confirm")
def card_confirm(body: CardIn, who: Relative) -> dict[str, Any]:
    emergency.confirm(who.visitor, body.field, body.memory_id, who.principal)
    return emergency.card(who.visitor, who.principal)


# ---- her rules ----------------------------------------------------------------------------------


@app.get("/rules")
def rules(who: Amma) -> dict[str, Any]:
    return {
        "always": consent.base_rules(),
        "hers": [
            {k: r.get(k) for k in ("id", "audience", "topic", "description", "description_hi")}
            for r in get_repo().list_consents(who.visitor)
        ],
        "log": get_repo().list_audit(who.visitor, limit=40),
    }


@app.post("/rules")
def add_rule(body: RuleIn, who: Amma) -> dict[str, Any]:
    rule = consent.propose_rule(
        who.visitor, audience=body.audience, topic=body.topic, except_emergency=True, language=who.language, source="tap"
    )
    consent.confirm_rule(who.visitor, rule["id"], True)
    return rules(who)


@app.delete("/rules/{rule_id}")
def remove_rule(rule_id: str, who: Amma) -> dict[str, Any]:
    if not consent.revoke_rule(who.visitor, rule_id):
        raise NotFound("That rule is already gone.")
    return rules(who)


# ---- notifications and openness -------------------------------------------------------------------


@app.get("/push/key")
def push_key() -> dict[str, str]:
    return {"key": push.vapid_public_key()}


@app.post("/push/subscribe")
def push_subscribe(body: dict[str, Any], who: Anyone) -> dict[str, bool]:
    push.subscribe(who.visitor, "parent" if who.id == "parent" else who.id, body)
    return {"ok": True}


@app.get("/model-calls")
def model_calls() -> dict[str, Any]:
    """Every call to the only model in this product. Counts and timings, never anyone's words."""
    client = get_client()
    return {
        "model": "Param 2 Embedding",
        "backend": client.backend,
        "connected": client.connected,
        "totals": client.totals,
        "purposes": {k: {"feature": p.feature, "what": p.what, "when": p.when} for k, p in PURPOSES.items()},
        "recent": client.recent_calls(),
        "sentences_checked_by": notes.checked_by(),
    }
