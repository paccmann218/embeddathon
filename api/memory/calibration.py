"""Cut-offs, measured rather than guessed.

`eval/run.py` sets these on the development half of the test set and writes
`data/calibration.json`. Until that file exists the values below are placeholders, and the API
reports `calibrated: false` so nobody mistakes them for measured ones.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

PATH = Path(__file__).resolve().parent.parent / "data" / "calibration.json"


@dataclass(frozen=True)
class CutOffs:
    answer: float = 0.60  # at or above: show the memory as the answer
    maybe: float = 0.50  # below: "nobody has told me"
    lead: float = 0.10  # between the two: show it only when it is this far ahead, else "is it one of these?"
    same_topic: float = 0.80  # two memories about the same thing, so the newest one wins
    same_question: float = 0.80  # the same question in other words
    intent: float = 0.50  # below: we do not know what kind of request this is
    intent_margin: float = 0.02  # closer than this to the runner-up: ask her
    care: float = 0.60  # a checked care sentence is worth offering
    topic: float = 0.40  # a note belongs to a visit-sheet topic
    calibrated: bool = False
    note: str = "placeholders, not measured yet"

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@lru_cache(maxsize=1)
def cutoffs() -> CutOffs:
    if not PATH.exists():
        return CutOffs()
    return CutOffs(**json.loads(PATH.read_text(encoding="utf-8")))
