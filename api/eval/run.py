"""The evaluation. One command, no key needed once the vectors are recorded:

    python -m eval.run              score the recorded vectors and rewrite EVALUATION.md
    python -m eval.run --record     fetch any missing vectors from Param 2 first (needs api/.env)

Cut-offs are chosen on the development half only, then the test half is scored with them fixed.
Facts are split, not questions, so all four wordings of a question land in the same half.
The product's own scoring code is used throughout (memory/recall.py, understand/intents.py).
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from collections import defaultdict
from dataclasses import asdict, replace
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np

import config
import emergency
from care import notes, visit_sheet
from core import clock
from eval import queries
from eval.keywords import KeywordSearch
from memory import calibration, rank, recall, store
from param2.client import Param2Client, VectorCache, get_client, shorten
from understand import intents
from visitors import sample_notes

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results.json"
TOUR = HERE.parent / "data" / "tour.json"
REPORT = HERE.parent.parent / "EVALUATION.md"
NAMES = {"hi": "Hindi", "kn": "Kannada", "en": "English", "hl": "Romanised Hindi"}
SIZES = (2048, 1024, 512, 256)
WRONG_COSTS = 2.0  # telling her something wrong is worse than saying "I don't know"
PICK_WORTH = 0.5  # choosing from three is better than nothing, and more work than an answer


def read(name: str) -> dict[str, list[list[str]]]:
    rows: dict[str, list[list[str]]] = defaultdict(list)
    for line in (HERE / name).read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            kind, *rest = line.split("\t")
            rows[kind].append(rest)
    return rows


class Data:
    def __init__(self) -> None:
        facts, talk = read("recall.tsv"), read("understanding.tsv")
        self.memories = [{"id": i, "language": lang, "text": t, "created_at": ""} for i, lang, t in facts["M"]]
        self.questions = [{"answer": None if i == "-" else i, "language": lang, "text": t} for i, lang, t in facts["Q"]]
        self.updates = [(old, new) for _, _, old, new in facts["U"]]
        self.requests = [{"label": label, "language": lang, "text": t} for label, lang, t in talk["I"]]
        self.notes = [{"care_id": None if i == "-" else i, "language": lang, "text": t} for i, lang, t in talk["C"]]
        self._check()

    def _check(self) -> None:
        ids = {m["id"] for m in self.memories}
        assert all(q["answer"] in ids for q in self.questions if q["answer"])
        shipped = {s for group in intents.examples().values() for s in group}
        shipped |= {s[lang] for s in notes.sentences() for lang in notes.LANGUAGES}
        leaked = [r["text"] for r in self.requests + self.notes if r["text"] in shipped]
        assert not leaked, f"test sentences also ship as examples: {leaked}"
        assert all(notes.get(n["care_id"]) for n in self.notes if n["care_id"])
        assert all(r["label"] in intents.examples() for r in self.requests)

    def half(self, rows: list[dict[str, Any]], part: str) -> list[dict[str, Any]]:
        """Development = even, test = odd. Answerable questions are split by fact."""
        out, seen = [], defaultdict(int)
        for row in rows:
            if row.get("answer"):
                number = int(row["answer"][1:])
            else:
                group = (row.get("label"), row["language"]) if "label" in row else (row["language"], row.get("care_id") is None)
                seen[group] += 1
                number = seen[group]
            if (number % 2 == 0) == (part == "dev"):
                out.append(row)
        return out


class Vectors:
    """Everything the evaluation needs, at one vector length."""

    def __init__(self, full: dict[str, np.ndarray], size: int) -> None:
        self._v = {k: shorten(v, size) if size < v.shape[-1] else v for k, v in full.items()}

    def __getitem__(self, key: str) -> np.ndarray:
        return self._v[key]


async def fetch(client: Param2Client, data: Data) -> dict[str, np.ndarray]:
    example_pairs = [(label, s) for label, group in intents.examples().items() for s in group]
    care_pairs = [(s["id"], s[lang]) for s in notes.sentences() for lang in notes.LANGUAGES]
    topic_pairs = [(name, d) for name, group in visit_sheet.topics().items() for d in group]
    tour = json.loads(TOUR.read_text(encoding="utf-8"))
    told = sample_notes()
    answer = {"text": tour["answer"]["text"], "answers": tour["answer"]["question"], "said_by": "rahul", "said_by_name": "Rahul"}
    plan = {
        "memories": ([m["text"] for m in data.memories], "memory.store"),
        "questions": ([q["text"] for q in data.questions], "memory.ask"),
        "questions_plain": ([q["text"] for q in data.questions], "questions.repeat"),
        "updates_old": ([o for o, _ in data.updates], "memory.store"),
        "updates_new": ([n for _, n in data.updates], "memory.store"),
        "requests": ([r["text"] for r in data.requests], "intent.turn"),
        "examples": ([s for _, s in example_pairs], "intent.examples"),
        "notes": ([n["text"] for n in data.notes], "care.note"),
        "care": ([t for _, t in care_pairs], "care.sentences"),
        "topics": ([d for _, d in topic_pairs], "visit.topics"),
        # not scored: recorded so the sample story and the guided tour work without a key
        "story": ([store.meaning(m) for m in told], "memory.store"),
        "story_sheet": ([m["text"] for m in told if m["category"] == "health"], "memory.store"),
        "tour_asks": (tour["asks"] + tour["family_asks"], "memory.ask"),
        "tour_requests": (tour["asks"], "intent.turn"),
        "tour_answer": ([store.meaning(answer)], "memory.store"),
        "tour_notes": (tour["helper_notes"], "care.note"),
        "card": (list(emergency.QUESTIONS.values()), "emergency.facts"),
    }
    return {name: await client.embed(texts, purpose=purpose) for name, (texts, purpose) in plan.items()}


# ---- choosing cut-offs (development half) ------------------------------------------------------


def best_cut(good: np.ndarray, bad: np.ndarray) -> float:
    """The cut that keeps the most good and the fewest bad, placed midway between neighbours."""
    values = np.unique(np.concatenate([good, bad]))
    cuts = (values[1:] + values[:-1]) / 2 if len(values) > 1 else values
    scores = [(good >= c).mean() - (bad >= c).mean() for c in cuts]
    top = np.flatnonzero(np.isclose(scores, max(scores)))
    return round(float(cuts[top[len(top) // 2]]), 3)


def matches_for(data: Data, v: Vectors, question: dict[str, Any]) -> list[recall.Match]:
    return recall.score_all(v["questions"][data.questions.index(question)], data.memories, v["memories"])


def worth(status: str, top_is_right: bool, in_three: bool, has_answer: bool) -> float:
    """What each outcome is worth to her. Used only to choose the cut-offs."""
    if status == "found":
        return 1.0 if top_is_right else -WRONG_COSTS
    if status == "unsure":
        return PICK_WORTH if in_three else 0.0
    return 0.0 if has_answer else 1.0


def choose_search(data: Data, v: Vectors, same_topic: float) -> dict[str, float]:
    """Try every combination of the three search cut-offs, and take the middle of the best ones."""
    vec = {m["id"]: x for m, x in zip(data.memories, v["memories"], strict=True)}
    open_cut = calibration.CutOffs(answer=2.0, maybe=-1.0, lead=-9.0, same_topic=same_topic)
    rows = []
    for q in data.half(data.questions, "dev"):
        ranked = matches_for(data, v, q)
        lead = recall.decide(ranked, vec, open_cut).lead
        ids = [m.memory["id"] for m in ranked[:3]]
        rows.append((ranked[0].score, lead or 0.0, ids[0] == q["answer"], q["answer"] in ids, q["answer"] is not None))

    low, high = min(r[0] for r in rows), max(r[0] for r in rows)
    grid = np.arange(np.floor(low * 100) / 100, high + 0.01, 0.005)
    best, winners = -np.inf, []
    for maybe in grid:
        for answer in grid[grid >= maybe]:
            for lead_cut in np.arange(0.0, 0.2, 0.005):
                total = 0.0
                for score, lead, right, in_three, has_answer in rows:
                    status = "unknown" if score < maybe else "found" if score >= answer or lead >= lead_cut else "unsure"
                    total += worth(status, right, in_three, has_answer)
                if total > best + 1e-9:
                    best, winners = total, []
                if total > best - 1e-9:
                    winners.append((maybe, answer, lead_cut))
    middle = np.median(np.array(winners), axis=0)
    pick = min(winners, key=lambda w: float(np.abs(np.array(w) - middle).sum()))
    return dict(zip(("maybe", "answer", "lead"), (round(float(x), 3) for x in pick), strict=True))


def choose_intent(data: Data, v: Vectors) -> dict[str, float]:
    """How sure is sure enough to act? Tuned on the development requests, plus every shipped example
    scored against all the others (leave one out), because 24 requests alone are too few."""
    labels = [label for label, group in intents.examples().items() for _ in group]
    rankings = [
        (r["label"], intents.rank_labels(v["requests"][data.requests.index(r)], labels, v["examples"]))
        for r in data.half(data.requests, "dev")
    ]
    for i, label in enumerate(labels):
        others = labels[:i] + labels[i + 1 :]
        rankings.append((label, intents.rank_labels(v["examples"][i], others, np.delete(v["examples"], i, axis=0))))
    rows = np.array([(rank[0][1], rank[0][1] - rank[1][1], rank[0][0] == label) for label, rank in rankings])
    best, winners = -np.inf, []
    for score_cut in np.arange(0.0, 0.6, 0.005):
        for margin in np.arange(0.0, 0.2, 0.005):
            acted = (rows[:, 0] >= score_cut) & (rows[:, 1] >= margin)
            total = float(np.where(rows[acted, 2] == 1, 1.0, -WRONG_COSTS).sum())
            if total > best + 1e-9:
                best, winners = total, []
            if total > best - 1e-9:
                winners.append((score_cut, margin))
    middle = np.median(np.array(winners), axis=0)
    pick = min(winners, key=lambda w: float(np.abs(np.array(w) - middle).sum()))
    return {"intent": round(float(pick[0]), 3), "intent_margin": round(float(pick[1]), 3)}


def choose_cutoffs(data: Data, v: Vectors) -> calibration.CutOffs:
    dev = data.half(data.questions, "dev")
    plain = v["questions_plain"]
    where = [(data.questions.index(q), q["answer"]) for q in dev if q["answer"]]
    same, different = [], []
    for a, (i, x) in enumerate(where):
        for j, y in where[a + 1 :]:
            (same if x == y else different).append(float(plain[i] @ plain[j]))
    updated = np.sum(v["updates_old"] * v["updates_new"], axis=1)
    unrelated = (v["memories"] @ v["memories"].T)[np.triu_indices(len(data.memories), 1)]

    same_topic = best_cut(updated, unrelated)
    care = (v["notes"] @ v["care"].T).max(axis=1)
    dev_notes = data.half(data.notes, "dev")
    fits = np.array([care[data.notes.index(n)] for n in dev_notes if n["care_id"]])
    no_fit = np.array([care[data.notes.index(n)] for n in dev_notes if not n["care_id"]])
    health = (v["care"] @ v["topics"].T).max(axis=1)
    household = (v["memories"] @ v["topics"].T).max(axis=1)
    return calibration.CutOffs(
        **choose_search(data, v, same_topic),
        same_topic=same_topic,
        same_question=best_cut(np.array(same), np.array(different)),
        **choose_intent(data, v),
        care=best_cut(fits, no_fit),
        topic=best_cut(health, household),
        calibrated=True,
        note="chosen on the development half by eval/run.py",
    )


# ---- scoring (test half) ------------------------------------------------------------------------


def share(flags: list[bool]) -> dict[str, Any]:
    """A percentage with a 95% bootstrap interval, so small numbers are not oversold."""
    if not flags:
        return {"n": 0, "value": None, "low": None, "high": None}
    x = np.array(flags, dtype=float)
    draws = np.random.default_rng(7).choice(x, (4000, len(x))).mean(axis=1)
    low, high = np.quantile(draws, [0.025, 0.975])
    return {"n": len(x), "value": float(x.mean()), "low": float(low), "high": float(high)}


def score_recall(data: Data, v: Vectors, cut: calibration.CutOffs) -> dict[str, Any]:
    by_id = {m["id"]: vec for m, vec in zip(data.memories, v["memories"], strict=True)}
    language_of = {m["id"]: m["language"] for m in data.memories}
    first, top3, outcome, refused = [], [], [], []
    pairs: dict[str, list[bool]] = defaultdict(list)
    failures = []
    for q in data.half(data.questions, "test"):
        ranked = matches_for(data, v, q)
        out = recall.decide(ranked, by_id, cut)
        shown = out.best.memory if out.best else None
        if q["answer"]:
            hit = ranked[0].memory["id"] == q["answer"]
            first.append(hit)
            top3.append(q["answer"] in [m.memory["id"] for m in ranked[:3]])
            pairs[f"{q['language']}>{language_of[q['answer']]}"].append(hit)
            result = "right" if shown and shown["id"] == q["answer"] else "wrong" if shown else out.status
            outcome.append(result)
        else:
            refused.append(shown is None)
            result = "wrong" if shown else "right"
        if result == "wrong":
            failures.append({"question": q["text"], "shown": shown["text"], "score": round(out.best.score, 3)})
    return {
        "first": share(first),
        "top3": share(top3),
        "answered_right": share([o == "right" for o in outcome]),
        "answered_wrong": share([o == "wrong" for o in outcome]),
        "asked_her_to_pick": share([o == "unsure" for o in outcome]),
        "said_unknown": share([o == "unknown" for o in outcome]),
        "no_answer_refused": share(refused),
        "by_language": {k: share(f) for k, f in sorted(pairs.items())},
        "failures": failures,
    }


def score_words(data: Data) -> dict[str, Any]:
    """Suraksha's earlier ranking: shared words only (memory/rank.py)."""
    first, top3, pairs = [], [], defaultdict(list)
    language_of = {m["id"]: m["language"] for m in data.memories}
    for q in data.half(data.questions, "test"):
        if not q["answer"]:
            continue
        ranked = sorted(data.memories, key=lambda m: -rank.overlap(m["text"], q["text"]))
        shared = [m["id"] for m in ranked if rank.overlap(m["text"], q["text"]) > 0]
        first.append(shared[:1] == [q["answer"]])
        top3.append(q["answer"] in shared[:3])
        pairs[f"{q['language']}>{language_of[q['answer']]}"].append(first[-1])
    return {"first": share(first), "top3": share(top3), "by_language": {k: share(f) for k, f in sorted(pairs.items())}}


def score_keywords(data: Data) -> dict[str, Any]:
    """Standard keyword search (eval/keywords.py), which shows its best match whenever a word is shared."""
    engine = KeywordSearch(data.memories)
    language_of = {m["id"]: m["language"] for m in data.memories}
    first, top3, nothing, refused, pairs = [], [], [], [], defaultdict(list)
    for q in data.half(data.questions, "test"):
        ids = [m["id"] for m in engine.search(q["text"])]
        if not q["answer"]:
            refused.append(not ids)
            continue
        first.append(ids[:1] == [q["answer"]])
        top3.append(q["answer"] in ids[:3])
        nothing.append(not ids)
        pairs[f"{q['language']}>{language_of[q['answer']]}"].append(first[-1])
    return {
        "first": share(first),
        "top3": share(top3),
        "answered_wrong": share([not right and not none for right, none in zip(first, nothing, strict=True)]),
        "said_unknown": share(nothing),
        "no_answer_refused": share(refused),
        "by_language": {k: share(f) for k, f in sorted(pairs.items())},
    }


def score_requests(data: Data, v: Vectors, cut: calibration.CutOffs) -> dict[str, Any]:
    labels = [label for label, group in intents.examples().items() for _ in group]
    right, wrong, asked, help_seen, medicine_flips, failures = [], [], [], [], [], []
    for r in data.half(data.requests, "test"):
        ranking = intents.rank_labels(v["requests"][data.requests.index(r)], labels, v["examples"])
        out = intents.choose(ranking, cut)
        right.append(out.intent == r["label"])
        wrong.append(out.intent not in (None, r["label"]))
        asked.append(out.intent is None)
        if r["label"] == "need_help":
            help_seen.append(out.maybe_help)
        if r["label"] in ("medicine_taken", "medicine_not_taken"):
            opposite = {"medicine_taken": "medicine_not_taken", "medicine_not_taken": "medicine_taken"}[r["label"]]
            medicine_flips.append(out.intent == opposite)
        if wrong[-1]:
            failures.append({"said": r["text"], "meant": r["label"], "understood": out.intent})
    return {
        "right": share(right),
        "wrong": share(wrong),
        "asked_her": share(asked),
        "help_offered": share(help_seen),
        "taken_and_not_taken_swapped": share(medicine_flips),
        "failures": failures,
    }


def score_notes(data: Data, v: Vectors, cut: calibration.CutOffs) -> dict[str, Any]:
    ids = [s["id"] for s in notes.sentences() for _ in notes.LANGUAGES]
    first, offered, swapped, refused = [], [], [], []
    for n in data.half(data.notes, "test"):
        best: dict[str, float] = {}
        for care_id, s in zip(ids, v["care"] @ v["notes"][data.notes.index(n)], strict=True):
            best[care_id] = max(best.get(care_id, -1.0), float(s))
        ranked = sorted(best.items(), key=lambda kv: -kv[1])
        close = [(notes.get(i), s) for i, s in ranked if s >= cut.care]
        shown = [s["id"] for s in notes.with_opposites(close)]
        if not n["care_id"]:
            refused.append(not shown)
            continue
        first.append(ranked[0][0] == n["care_id"])
        offered.append(n["care_id"] in shown)
        if opposite := notes.get(n["care_id"])["opposite"]:
            swapped.append(ranked[0][0] == opposite)
    return {
        "first": share(first),
        "offered": share(offered),
        "opposite_ranked_first": share(swapped),
        "unrelated_refused": share(refused),
    }


# ---- the report -----------------------------------------------------------------------------------


def pct(s: dict[str, Any], interval: bool = True) -> str:
    if s["value"] is None:
        return "no data"
    text = f"{100 * s['value']:.0f}%"
    return f"{text} ({100 * s['low']:.0f} to {100 * s['high']:.0f})" if interval else text


def report(r: dict[str, Any]) -> str:
    p, w, q, c, cut = r["param2"], r["words"], r["requests"], r["notes"], r["cutoffs"]
    k = r["keywords"]
    flows = sorted({*p["by_language"], *w["by_language"]})
    lines = [
        "# Evaluation",
        "",
        "Written by `python -m eval.run` from the recorded Param 2 vectors. Run it again and you get the same numbers, with no key.",
        "",
        "## In short",
        "",
        f"- **Right memory first:** {pct(p['first'])} with Param 2, against {pct(w['first'])} with the word matching Suraksha used before.",
        f"- **Shown to her and wrong:** {pct(p['answered_wrong'])} of questions that had an answer.",
        f"- **Said “I don't know” when nobody had told it:** {pct(p['no_answer_refused'])}.",
        "",
        f"Brackets are 95% bootstrap intervals. The test half is small ({p['first']['n']} answerable questions and "
        f"{p['no_answer_refused']['n']} with no answer), so small differences mean little. The four wordings of each "
        "question are related, so the true uncertainty is somewhat wider than the brackets.",
        "",
        "## What she actually sees",
        "",
        "| Outcome, for questions with an answer | Share |",
        "|---|---|",
        f"| The right memory | {pct(p['answered_right'])} |",
        f"| “Is it one of these?” | {pct(p['asked_her_to_pick'])} |",
        f"| “Nobody has told me”, although someone had | {pct(p['said_unknown'])} |",
        f"| A wrong memory | {pct(p['answered_wrong'])} |",
        "",
        "## Compared with keyword search",
        "",
        "The same questions and notes, given to BM25, the formula behind most keyword search engines, with its usual settings. "
        "It shows its best match whenever a word is shared.",
        "",
        "| Measure | Param 2 | Keyword search (BM25) |",
        "|---|---|---|",
        f"| Right note ranked first | {pct(p['first'])} | {pct(k['first'])} |",
        f"| Right note in the top three | {pct(p['top3'])} | {pct(k['top3'])} |",
        f"| A wrong note shown to her | {pct(p['answered_wrong'])} | {pct(k['answered_wrong'])} |",
        f"| Nothing shown, although someone had told it | {pct(p['said_unknown'])} | {pct(k['said_unknown'])} |",
        f"| No answer existed, and it didn't show one | {pct(p['no_answer_refused'])} | {pct(k['no_answer_refused'])} |",
        "",
        "Every question, with what each method returned, is in [TEST_QUERIES.md](TEST_QUERIES.md).",
        "",
        "## Search, by language",
        "",
        "Right memory ranked first. “Hindi → English” means a Hindi question and an English note.",
        "",
        "| Question → note | Questions | Param 2 | Word matching |",
        "|---|---|---|---|",
    ]
    for flow in flows:
        a, b = flow.split(">")
        lines.append(
            f"| {NAMES[a]} → {NAMES[b]} | {p['by_language'][flow]['n']} | {pct(p['by_language'][flow], False)} "
            f"| {pct(w['by_language'][flow], False)} |"
        )
    lines += [
        f"| **All** | {p['first']['n']} | **{pct(p['first'], False)}** | **{pct(w['first'], False)}** |",
        "",
        f"In the top three: {pct(p['top3'])} with Param 2, {pct(w['top3'])} with word matching.",
        "",
        "## Understanding a request",
        "",
        "| Measure | Share |",
        "|---|---|",
        f"| Understood correctly | {pct(q['right'])} |",
        f"| Not sure, so it asked her | {pct(q['asked_her'])} |",
        f"| Misunderstood | {pct(q['wrong'])} |",
        f"| Calls for help where help was offered | {pct(q['help_offered'])} |",
        f"| “Took it” and “didn't take it” swapped | {pct(q['taken_and_not_taken_swapped'])} |",
        "",
        "A swap cannot change the medicine log: every entry needs her tap.",
        "",
        "## Care notes",
        "",
        "| Measure | Share |",
        "|---|---|",
        f"| The right sentence ranked first | {pct(c['first'])} |",
        f"| The right sentence among those offered | {pct(c['offered'])} |",
        f"| The opposite sentence ranked first | {pct(c['opposite_ranked_first'])} |",
        f"| Unrelated notes offered nothing | {pct(c['unrelated_refused'])} |",
        "",
        "The opposite row is why a sentence and its opposite are always offered together.",
        "",
        "## Shorter vectors",
        "",
        "| Numbers per text | Right memory first | “I don't know” when it should |",
        "|---|---|---|",
    ]
    lines += [
        f"| {size} | {pct(row['first'])} | {pct(row['no_answer_refused'])} |"
        for size, row in ((s, r["sizes"][str(s)]) for s in SIZES if str(s) in r["sizes"])
    ]
    lines += [
        "",
        "Each size has its own cut-offs, chosen on its own development half. The product uses the full length.",
        "",
        "## Where it fails",
        "",
    ]
    if p["failures"]:
        lines += ["| Question | Wrongly shown | Score |", "|---|---|---|"]
        lines += [f"| {f['question']} | {f['shown']} | {f['score']} |" for f in p["failures"]]
    else:
        lines.append("No wrong memory was shown on this test half. That is not proof it never happens.")
    if q["failures"]:
        lines += ["", "| She said | She meant | It understood |", "|---|---|---|"]
        lines += [f"| {f['said']} | `{f['meant']}` | `{f['understood']}` |" for f in q["failures"]]
    lines += [
        "",
        "## How it was done",
        "",
        "- The set has 60 memories, 160 questions (40 with no answer), 64 requests and 36 care notes, in `api/eval/`.",
        f"- Cut-offs were chosen on the development half, where a wrong answer costs {WRONG_COSTS:g} times what a right one earns "
        f"and a pick list that contains the answer earns {PICK_WORTH:g}. "
        "The test half was then scored with them fixed.",
        "- After looking at mistakes on the development half, the search rule gained its “lead” test and more example requests were "
        "written. Any example that was nearly the same as a test request was taken out again, so the test half stays unseen.",
        "- Facts are split between halves, so different wordings of one question never cross over. All 60 memories are searched in both halves.",
        "- The cut-offs for “the same fact, updated” and for visit-sheet topics had too little data to split, so they are not separately tested.",
        "- **The sentences were drafted by an AI (Claude) before any score was seen.** Who has checked them is noted at the top of each file. "
        "Sentences written by real families would be a harder and better test.",
        "",
        f"Cut-offs in use: show an answer at {cut['answer']}; from {cut['maybe']}, show it only if it leads the next memory by "
        f"{cut['lead']}, otherwise ask “is it one of these?”; "
        f"same question at {cut['same_question']}, care sentence at {cut['care']}.",
        "",
        f"Vectors recorded {r['recorded_at']}. Vector length {r['vector_length']}.",
        "",
    ]
    return "\n".join(lines)


# ---- running ----------------------------------------------------------------------------------------


def recorded_only() -> Param2Client:
    """A client with no address: anything not recorded raises instead of being fetched."""
    if not config.RECORDED_VECTORS.exists():
        sys.exit("No recorded vectors yet. Run: python -m eval.run --record")
    return Param2Client(base_url="", api_key="", model="", recorded=VectorCache(config.RECORDED_VECTORS, read_only=True))


async def record(data: Data) -> None:
    live = get_client()
    if not live.connected:
        sys.exit("Param 2 is not connected. Fill in api/.env first.")
    live.used_keys = set()
    vectors = await fetch(live, data)
    # A fresh file holding exactly what the plan above used, and nothing any visitor ever typed.
    fresh = config.RECORDED_VECTORS.with_suffix(".new")
    fresh.unlink(missing_ok=True)
    live.export(fresh, live.used_keys)
    live.close_recorded()
    fresh.replace(config.RECORDED_VECTORS)
    RESULTS.with_name("recorded.json").write_text(
        json.dumps(
            {
                "recorded_at": datetime.now(clock.ZONE).strftime("%d %B %Y, %H:%M IST"),
                "backend": live.backend,
                "model": config.PARAM2_MODEL,
                "vector_length": int(vectors["memories"].shape[1]),
            },
            indent=1,
        )
        + "\n",
        encoding="utf-8",
    )


async def write_queries(data: Data, results: dict[str, Any]) -> None:
    v = Vectors(await fetch(recorded_only(), data), results["vector_length"])
    queries.write(data, v, calibration.CutOffs(**results["cutoffs"]))


async def score(data: Data) -> dict[str, Any]:
    full = await fetch(recorded_only(), data)
    length = full["memories"].shape[1]
    sizes = {}
    for size in (s for s in SIZES if s <= length):
        v = Vectors(full, size)
        sizes[str(size)] = score_recall(data, v, choose_cutoffs(data, v))
    v = Vectors(full, length)
    cut = choose_cutoffs(data, v)
    meta = json.loads(RESULTS.with_name("recorded.json").read_text(encoding="utf-8"))
    return {
        **meta,
        "cutoffs": asdict(replace(cut)),
        "param2": score_recall(data, v, cut),
        "words": score_words(data),
        "keywords": score_keywords(data),
        "requests": score_requests(data, v, cut),
        "notes": score_notes(data, v, cut),
        "sizes": sizes,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--record", action="store_true", help="fetch missing vectors from Param 2 first")
    args = parser.parse_args()
    data = Data()
    if args.record:
        asyncio.run(record(data))
    results = asyncio.run(score(data))
    RESULTS.write_text(json.dumps(results, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    calibration.PATH.write_text(json.dumps(results["cutoffs"], indent=1) + "\n", encoding="utf-8", newline="\n")
    REPORT.write_text(report(results), encoding="utf-8", newline="\n")
    asyncio.run(write_queries(data, results))
    p = results["param2"]
    print(f"right memory first: {pct(p['first'])}   word matching: {pct(results['words']['first'])}")
    print(f"wrong memory shown: {pct(p['answered_wrong'])}   said 'I don't know' when it should: {pct(p['no_answer_refused'])}")
    print(f"written: {REPORT.name}, {queries.PAGE.name}, eval/test_queries.csv, eval/results.json, data/calibration.json")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
