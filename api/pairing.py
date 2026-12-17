"""Joining Amma's watch to the same home as her tablet, with a six-digit code.

A code works once, for ten minutes. Guessing is limited for everyone together, because a code is short.
"""

from __future__ import annotations

import secrets
import time
from collections import deque

import visitors
from core.errors import NotFound

LIFE_S = 600
TRIES_PER_MINUTE = 20
_codes: dict[str, tuple[str, float]] = {}
_tries: deque[float] = deque()


def code_for(visitor: str) -> str:
    now = time.monotonic()
    for code in [c for c, (owner, until) in _codes.items() if owner == visitor or until < now]:
        del _codes[code]
    while (code := f"{secrets.randbelow(1_000_000):06d}") in _codes:
        pass
    _codes[code] = (visitor, now + LIFE_S)
    return code


def redeem(code: str) -> str:
    now = time.monotonic()
    while _tries and now - _tries[0] > 60:
        _tries.popleft()
    if len(_tries) >= TRIES_PER_MINUTE:
        raise visitors.TooFast("Too many tries. Please wait a minute.")
    _tries.append(now)
    visitor, until = _codes.pop(code, ("", 0.0))
    if until < now:
        raise NotFound("That code is wrong or too old. Please get a new one.")
    return visitors.check(visitor)
