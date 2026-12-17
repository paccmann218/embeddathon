"""Today's medicines. Every answer here comes from the medicine log, never from similarity."""

from __future__ import annotations

from typing import Any

from core import clock
from proactive import reminders
from store.repo import get_repo


def today(parent_id: str) -> list[dict[str, Any]]:
    day = clock.local_date()
    log = {row["reminder_id"]: row for row in get_repo().list_adherence(parent_id, day, day)}
    rows = []
    for reminder in reminders.active(parent_id):
        if not reminders.is_medicine(reminder):
            continue
        entry = log.get(reminder["id"]) or {}
        taken = entry.get("status") == "taken"
        name = reminders.spoken_name(reminder)
        rows.append(
            {
                "id": reminder["id"],
                "names": reminder.get("names") or {"hi-IN": name, "kn-IN": name, "en-IN": name},
                "time": reminder.get("time_hhmm"),
                "taken": taken,
                "taken_at": clock.hhmm(clock.parse_iso(entry["at"])) if taken else None,
            }
        )
    return sorted(rows, key=lambda r: r["time"] or "")
