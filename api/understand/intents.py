"""What kind of request is this? Param 2 compares her words with labelled example sentences.

There is no trained classifier and no prompt: a label's score is the average of its three closest
examples, after taking away what all the examples have in common (short spoken sentences look
rather alike to the model, and that shared part hides the differences). Adding a language or a phrase means adding a line to data/intents.json.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

from memory.calibration import CutOffs, cutoffs
from param2.client import get_client

PATH = Path(__file__).resolve().parent.parent / "data" / "intents.json"
TOP_K = 3
#: A possible call for help is taken seriously even when it only comes a close second. Whenever we
#: are not sure what she said, help is offered too.
HELP_MARGIN = 0.05


@dataclass(frozen=True)
class Understanding:
    intent: str | None  # None: not sure, so ask her
    ranking: tuple[tuple[str, float], ...]  # best first
    maybe_help: bool

    def as_dict(self) -> dict[str, Any]:
        return {
            "intent": self.intent,
            "maybe_help": self.maybe_help,
            "ranking": [{"intent": name, "score": round(score, 3)} for name, score in self.ranking[:3]],
        }


@lru_cache(maxsize=1)
def examples() -> dict[str, list[str]]:
    return json.loads(PATH.read_text(encoding="utf-8"))["examples"]


def _unit(v: np.ndarray) -> np.ndarray:
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def rank_labels(vec: np.ndarray, labels: list[str], vectors: np.ndarray) -> list[tuple[str, float]]:
    common = vectors.mean(axis=0)
    similarity = _unit(vectors - common) @ _unit(vec - common)
    names = np.array(labels)
    scores = {name: float(np.sort(similarity[names == name])[-TOP_K:].mean()) for name in dict.fromkeys(labels)}
    return sorted(scores.items(), key=lambda kv: kv[1], reverse=True)


def choose(ranking: list[tuple[str, float]], cut: CutOffs) -> Understanding:
    (best, score), (_, second) = ranking[0], ranking[1]
    scores = dict(ranking)
    sure = score >= cut.intent and score - second >= cut.intent_margin
    help_score = scores.get("need_help", 0.0)
    maybe_help = not sure or best == "need_help" or (help_score >= cut.intent and score - help_score <= HELP_MARGIN)
    return Understanding(best if sure else None, tuple(ranking), maybe_help)


async def understand(text: str) -> Understanding:
    client = get_client()
    pairs = [(label, sentence) for label, sentences in examples().items() for sentence in sentences]
    vectors = await client.embed([s for _, s in pairs], purpose="intent.examples")
    vec = (await client.embed([text], purpose="intent.turn"))[0]
    return choose(rank_labels(vec, [label for label, _ in pairs], vectors), cutoffs())
