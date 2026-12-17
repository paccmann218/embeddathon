"""Every demo visitor gets a private copy of the sample story, so judges never see each other's changes.

The visitor id is a long random token and works like a link password. Copies live in memory and
disappear when the server restarts or the limit is reached (oldest first).
"""

from __future__ import annotations

import json
import re
import secrets
import time
from collections import OrderedDict, deque
from datetime import timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any

import voice_notes
from config import MAX_VISITORS, TURNS_PER_MINUTE
from core import clock
from core.errors import NotFound, SurakshaError
from memory import store
from param2.client import get_client
from proactive import reminders
from store.repo import get_repo

PATH = Path(__file__).resolve().parent / "data" / "story.json"
_ID = re.compile(r"^v[0-9a-f]{32}$")
_active: OrderedDict[str, deque[float]] = OrderedDict()
MISSED_DAYS = (4, 9, 17)  # days ago, evening dose, in the sample story


class TooFast(SurakshaError):
    status = 429
    code = "too_fast"


@lru_cache(maxsize=1)
def story() -> dict[str, Any]:
    return json.loads(PATH.read_text(encoding="utf-8"))


def ids() -> list[str]:
    return list(_active)


async def start() -> str:
    while len(_active) >= MAX_VISITORS:
        oldest, _ = _active.popitem(last=False)
        _remove(oldest)
    visitor = f"v{secrets.token_hex(16)}"
    await seed(visitor)
    _active[visitor] = deque()
    return visitor


async def reset(visitor: str) -> None:
    check(visitor)
    _remove(visitor)
    await seed(visitor)


def check(visitor: str | None) -> str:
    if not visitor or not _ID.match(visitor) or visitor not in _active:
        raise NotFound("This demo copy has expired. Please start again.")
    _active.move_to_end(visitor)
    return visitor


def count_turn(visitor: str) -> None:
    recent = _active[visitor]
    now = time.monotonic()
    while recent and now - recent[0] > 60:
        recent.popleft()
    if len(recent) >= TURNS_PER_MINUTE:
        raise TooFast("That's a lot at once. Please wait a minute.")
    recent.append(now)


def _remove(visitor: str) -> None:
    get_repo().wipe(visitor)
    voice_notes.delete_all(visitor)


def sample_notes() -> list[dict[str, Any]]:
    data = story()
    names = {"parent": data["profile"]["name"], **{m["id"]: m["name"] for m in data["members"]}}
    return [{**m, "said_by_name": names[m["said_by"]]} for m in data["memories"]]


async def seed(parent_id: str) -> None:
    data = story()
    repo = get_repo()
    repo.put_profile(parent_id, {**data["profile"], "pinned": [], "card": {}})
    for member in data["members"]:
        repo.put_member(parent_id, member)

    for index, medicine in enumerate(data["medicines"]):
        spec = reminders.ReminderSpec(
            kind="time",
            recurrence="daily",
            category="medicine",
            **{k: medicine[k] for k in ("text", "medicine_name", "dose", "time_hhmm")},
        )
        reminder = {**reminders.create(parent_id, spec, created_by="family"), "names": medicine["names"]}
        repo.put_reminder(parent_id, reminder)
        for ago in range(1, 30):
            day = clock.days_ago(ago)
            missed = index == 1 and ago in MISSED_DAYS
            at = clock.at_local(day, medicine["time_hhmm"]) + timedelta(minutes=6)
            row = {
                "status": "missed" if missed else "taken",
                "at": clock.iso(at),
                "text": medicine["text"],
                "category": "medicine",
            }
            repo.put_adherence(parent_id, day, reminder["id"], row)

    # One request for the whole story; every remember() below then finds its vector in the cache.
    told = sample_notes()
    await get_client().embed([store.meaning(m) for m in told], purpose="memory.store")
    now = clock.now()
    for m in told:
        await store.remember(
            parent_id,
            m["text"],
            said_by=m["said_by"],
            said_by_name=m["said_by_name"],
            visibility=m["visibility"],
            language=m["language"],
            source="sample_story",
            category=m["category"],
            care_id=m["care_id"],
            created_at=clock.iso(now - timedelta(days=m["days_ago"])),
        )
