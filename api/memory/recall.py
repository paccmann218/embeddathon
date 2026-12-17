"""Finding the right memory by meaning, and admitting when there isn't one.

Param 2 gives each text a vector; the rest of this file is arithmetic anyone can check:

  score   = cosine similarity, nothing else
  lead    = how far the best memory is ahead of the next one about something different
            (two care notes on one topic, like yesterday's lunch and today's, are not rivals)
  found   = score >= `answer`, or score >= `maybe` with a lead of at least `lead`
  unsure  = score >= `maybe` but too close to call: she picks from up to three
  unknown = below `maybe`: say so, and offer to ask family
  newest  = among matching memories about the same thing, the latest one is the answer
"""

from __future__ import annotations

import contextlib
from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any, Literal

import numpy as np

from care import notes
from core.errors import SurakshaError
from memory import store
from memory.calibration import CutOffs, cutoffs
from param2.client import get_client


@dataclass(frozen=True)
class Match:
    memory: dict[str, Any]
    score: float


@dataclass(frozen=True)
class Recall:
    status: Literal["found", "unsure", "unknown"]
    matches: list[Match] = field(default_factory=list)  # best first
    best: Match | None = None
    replaced: Match | None = None  # an older memory the newest one overrides
    lead: float | None = None  # None when there was nothing different to compare with
    cutoffs: CutOffs = field(default_factory=CutOffs)

    def why(self) -> dict[str, Any]:
        """What the "Why this answer?" panel shows."""
        top = self.best or (self.matches[0] if self.matches else None)
        others = [m for m in self.matches if top is None or m.memory["id"] != top.memory["id"]]
        return {
            "status": self.status,
            "score": round(top.score, 3) if top else None,
            "lead": round(self.lead, 3) if self.lead is not None else None,
            "answer_cutoff": self.cutoffs.answer,
            "maybe_cutoff": self.cutoffs.maybe,
            "lead_cutoff": self.cutoffs.lead,
            "calibrated": self.cutoffs.calibrated,
            "compared_with": len(self.matches),
            "runner_up": {"text": others[0].memory["text"], "score": round(others[0].score, 3)} if others else None,
            "replaced": self.replaced.memory["text"] if self.replaced else None,
        }


def care_topic(memory: dict[str, Any]) -> str | None:
    sentence = notes.get(memory.get("care_id"))
    return sentence["topic"] if sentence else None


def score_all(question_vec: np.ndarray, memories: Sequence[dict[str, Any]], vectors: np.ndarray) -> list[Match]:
    matches = [Match(m, float(s)) for m, s in zip(memories, vectors @ question_vec, strict=True)]
    return sorted(matches, key=lambda m: m.score, reverse=True)


def decide(matches: list[Match], vectors_by_id: dict[str, np.ndarray], cut: CutOffs) -> Recall:
    if not matches:
        return Recall("unknown", cutoffs=cut)
    top = matches[0]
    top_vec = vectors_by_id[top.memory["id"]]
    about_the_same, different = [top], []
    for m in matches[1:]:
        if float(vectors_by_id[m.memory["id"]] @ top_vec) >= cut.same_topic:
            about_the_same.append(m)
        elif not (care_topic(m.memory) and care_topic(m.memory) == care_topic(top.memory)):
            different.append(m)
    lead = top.score - different[0].score if different else None

    if top.score < cut.maybe:
        return Recall("unknown", matches, cutoffs=cut, lead=lead)
    if top.score < cut.answer and (lead is None or lead < cut.lead):
        return Recall("unsure", matches, cutoffs=cut, lead=lead)
    versions = [m for m in about_the_same if m.score >= cut.maybe]
    newest = max(versions, key=lambda m: (m.memory.get("created_at", ""), m.score))
    older = [m for m in versions if m.memory["id"] != newest.memory["id"]]
    return Recall("found", matches, best=newest, replaced=older[0] if older else None, cutoffs=cut, lead=lead)


async def prepare(question: str) -> None:
    """Fetch the question's vector into the cache, so `recall` doesn't have to wait for it."""
    with contextlib.suppress(SurakshaError):  # if it matters, `recall` will try again and say so
        await get_client().embed([question], purpose="memory.ask")


async def recall(question: str, memories: Sequence[dict[str, Any]], *, purpose: str = "memory.ask") -> Recall:
    """`memories` must already be limited to what the asker is allowed to see."""
    cut = cutoffs()
    if not memories:
        return Recall("unknown", cutoffs=cut)
    client = get_client()
    question_vec = (await client.embed([question], purpose=purpose))[0]
    vectors = await client.embed([store.meaning(m) for m in memories], purpose="memory.store")
    matches = score_all(question_vec, memories, vectors)
    by_id = {m["id"]: v for m, v in zip(memories, vectors, strict=True)}
    return decide(matches, by_id, cut)
