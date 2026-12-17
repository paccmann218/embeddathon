"""WhatsApp, SMS and calls, in practice mode only.

This build never contacts a real phone. It records exactly what would have been sent and the
screens say "practice". Real browser notifications (push.py) are separate and do work.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Any, Literal

from core import clock
from core.ids import new_id
from store.repo import get_repo

Channel = Literal["whatsapp", "sms", "voice"]
Status = Literal["simulated", "skipped"]
_E164 = re.compile(r"^\+[0-9]\d{7,14}$")


@dataclass(frozen=True)
class OutreachResult:
    channel: Channel
    status: Status
    to: str = ""
    error: str | None = None

    def as_dict(self) -> dict[str, Any]:
        # Practice mode delivers nothing, so nothing here may read as delivered.
        return {**asdict(self), "delivered": False, "practice": True}


def _record(
    parent_id: str, result: OutreachResult, *, body: str, member_id: str, purpose: str, related_id: str
) -> OutreachResult:
    get_repo().put_outreach(
        parent_id,
        {
            "id": new_id(),
            "at": clock.iso(clock.now()),
            **result.as_dict(),
            "body": body[:600],
            "member_id": member_id,
            "purpose": purpose,
            "related_id": related_id,
        },
    )
    return result


def _practice(channel: Channel, to: str) -> OutreachResult:
    phone = re.sub(r"[\s-]", "", to or "")
    if not _E164.match(phone):
        return OutreachResult(channel, "skipped", to, error="no valid phone number")
    return OutreachResult(channel, "simulated", phone)


async def send_message(
    parent_id: str, *, to: str, body: str, member_id: str, purpose: str, related_id: str, prefer: Channel = "whatsapp"
) -> list[OutreachResult]:
    result = _practice(prefer, to)
    return [_record(parent_id, result, body=body, member_id=member_id, purpose=purpose, related_id=related_id)]


async def place_call(
    parent_id: str,
    *,
    to: str,
    say: str,
    language: str,
    member_id: str,
    purpose: str,
    related_id: str,
    ack_token: str | None = None,
) -> OutreachResult:
    del language, ack_token  # kept so channel.py can stay exactly as it was in Suraksha
    result = _practice("voice", to)
    return _record(parent_id, result, body=say, member_id=member_id, purpose=purpose, related_id=related_id)
