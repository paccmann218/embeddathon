"""One page for the doctor: the last 30 days in the family's own words, grouped by topic.

Confirmed care sentences already carry a topic. Free notes are grouped by Param 2. Medicine counts
come from the medicine log. Nothing is summarised, scored or interpreted.
"""

from __future__ import annotations

import json
from datetime import timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any

from care import notes
from core import clock
from memory import store
from memory.calibration import cutoffs
from param2.client import get_client
from store.repo import get_repo

PATH = Path(__file__).resolve().parent.parent / "data" / "topics.json"
DAYS = 30


@lru_cache(maxsize=1)
def topics() -> dict[str, list[str]]:
    return json.loads(PATH.read_text(encoding="utf-8"))


async def _topic_of(texts: list[str]) -> list[str]:
    if not texts:
        return []
    client = get_client()
    flat = [(name, d) for name, descriptions in topics().items() for d in descriptions]
    described = await client.embed([d for _, d in flat], purpose="visit.topics")
    similarity = await client.embed(texts, purpose="memory.store") @ described.T
    return [flat[int(row.argmax())][0] if float(row.max()) >= cutoffs().topic else "other" for row in similarity]


async def build(parent_id: str, principal: store.Principal) -> dict[str, Any]:
    since = clock.iso(clock.now() - timedelta(days=DAYS))
    rows = [m for m in store.visible_to(parent_id, principal) if m["category"] == "health" and m["created_at"] >= since]
    free = [m for m in rows if not m.get("care_id")]
    guessed = dict(zip((m["id"] for m in free), await _topic_of([m["text"] for m in free]), strict=True))
    groups: dict[str, list[dict[str, Any]]] = {}
    for memory in store.newest_first(rows):
        sentence = notes.get(memory.get("care_id"))
        topic = sentence["topic"] if sentence else guessed[memory["id"]]
        groups.setdefault(topic, []).append(
            {
                "date": clock.local_date(clock.parse_iso(memory["created_at"])),
                "text": memory["text"],
                "language": memory["language"],
                "in_languages": notes.in_languages(memory.get("care_id")),
                "said_by_name": memory["said_by_name"],
                "grouped_by": "checked sentence" if sentence else "Param 2",
            }
        )
    doses = get_repo().list_adherence(parent_id, clock.days_ago(DAYS - 1), clock.local_date())
    return {
        "days": DAYS,
        "groups": [{"topic": t, "notes": n} for t, n in sorted(groups.items(), key=lambda kv: -len(kv[1]))],
        "medicines": {
            "taken": sum(d.get("status") == "taken" for d in doses),
            "missed": sum(d.get("status") == "missed" for d in doses),
            "source": "medicine log",
        },
    }
