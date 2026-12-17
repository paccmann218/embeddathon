"""TEST_QUERIES.md: every held-out test item, what the product returned, and what keyword search would return.

Written by `python -m eval.run` with the product's own code (memory/recall.py, understand/intents.py,
care/notes.py). Nothing here is chosen by hand: the page lists the whole test half, failures included.
"""

from __future__ import annotations

import csv
from itertools import groupby
from pathlib import Path
from typing import Any

from care import notes
from eval.glosses import ENGLISH
from eval.keywords import KeywordSearch
from memory import calibration, recall
from understand import intents

PAGE = Path(__file__).resolve().parents[2] / "TEST_QUERIES.md"
SHEET = Path(__file__).resolve().parent / "test_queries.csv"
NAMES = {"hi": "Hindi", "kn": "Kannada", "en": "English", "hl": "Hindi in English letters"}
MARK = {"right": "✅", "list": "🟡", "held": "⚪", "wrong": "❌"}
ASKED_FOR = {
    "ask_memory": "a question about her notes",
    "remember": "something to remember",
    "medicine_question": "did I take my tablet?",
    "medicine_taken": "I took my tablet",
    "medicine_not_taken": "I didn't take my tablet",
    "dose_question": "a question about a dose",
    "tell_family": "a message for family",
    "need_help": "a call for help",
    "forget": "forget something",
    "greeting": "a greeting",
}


# ---- what happened -------------------------------------------------------------------------------


def searches(data: Any, v: Any, cut: calibration.CutOffs) -> list[dict[str, Any]]:
    vectors = {m["id"]: x for m, x in zip(data.memories, v["memories"], strict=True)}
    by_id = {m["id"]: m for m in data.memories}
    keywords = KeywordSearch(data.memories)
    rows = []
    for q in data.half(data.questions, "test"):
        ranked = recall.score_all(v["questions"][data.questions.index(q)], data.memories, v["memories"])
        out = recall.decide(ranked, vectors, cut)
        if out.best:
            verdict = "right" if out.best.memory["id"] == q["answer"] else "wrong"
        else:
            verdict = "list" if out.status == "unsure" else "held"
        hits = keywords.search(q["text"])
        rows.append(
            {
                "question": q["text"],
                "language": q["language"],
                "answer": by_id.get(q["answer"]),
                "verdict": verdict,
                "shown": out.best.memory if out.best else None,
                "options": [m.memory for m in ranked if m.score >= cut.maybe][:3] if verdict == "list" else [],
                "score": (out.best or ranked[0]).score,
                "place": next((n for n, m in enumerate(ranked, 1) if m.memory["id"] == q["answer"]), None),
                "keyword": hits[0] if hits else None,
                "keyword_verdict": "held" if not hits else "right" if hits[0]["id"] == q["answer"] else "wrong",
            }
        )
    return rows


def requests(data: Any, v: Any, cut: calibration.CutOffs) -> list[dict[str, Any]]:
    labels = [label for label, group in intents.examples().items() for _ in group]
    rows = []
    for r in data.half(data.requests, "test"):
        out = intents.choose(intents.rank_labels(v["requests"][data.requests.index(r)], labels, v["examples"]), cut)
        verdict = "right" if out.intent == r["label"] else "held" if out.intent is None else "wrong"
        rows.append({**r, "understood": out.intent, "verdict": verdict})
    return rows


def care(data: Any, v: Any, cut: calibration.CutOffs) -> list[dict[str, Any]]:
    ids = [s["id"] for s in notes.sentences() for _ in notes.LANGUAGES]
    rows = []
    for n in data.half(data.notes, "test"):
        best: dict[str, float] = {}
        for care_id, score in zip(ids, v["care"] @ v["notes"][data.notes.index(n)], strict=True):
            best[care_id] = max(best.get(care_id, -1.0), float(score))
        ranked = sorted(best.items(), key=lambda kv: -kv[1])
        offered = notes.with_opposites([(notes.get(i), s) for i, s in ranked if s >= cut.care])
        has_it = any(s["id"] == n["care_id"] for s in offered)
        rows.append(
            {
                **n,
                "means": notes.get(n["care_id"]),
                "offered": offered,
                "first": ranked[0][0] == n["care_id"],
                "verdict": "right" if has_it or not (n["care_id"] or offered) else "wrong",
            }
        )
    return rows


# ---- the page ------------------------------------------------------------------------------------


def english(memory: dict[str, Any]) -> str:
    return memory["text"] if memory["language"] == "en" else ENGLISH[memory["id"]]


def cell(text: str) -> str:
    return text.replace("|", "\\|")


def quoted(memory: dict[str, Any]) -> str:
    return f"“{cell(english(memory))}”"


def returned(row: dict[str, Any]) -> str:
    score = f"({row['score']:.2f})"
    if row["verdict"] == "right":
        return f"✅ The right note {score}"
    if row["verdict"] == "wrong":
        return f"❌ A wrong note {score}: {quoted(row['shown'])}"
    if row["verdict"] == "held":
        return f"⚪ “Nobody has told me. Shall I ask Rahul?” {score}"
    options = "; ".join(f"**{quoted(m)}**" if m is row["answer"] else quoted(m) for m in row["options"])
    return f"🟡 “Is it one of these?” {score}: {options}"


def by_keyword(row: dict[str, Any]) -> str:
    if row["keyword_verdict"] == "held":
        return "⚪ Nothing"
    return "✅ The right note" if row["keyword_verdict"] == "right" else f"❌ {quoted(row['keyword'])}"


def tally(rows: list[dict[str, Any]], key: str, verdict: str) -> str:
    n = sum(r[key] == verdict for r in rows)
    return f"{n} of {len(rows)} ({100 * n / len(rows):.0f}%)"


def summary(known: list[dict[str, Any]], unknown: list[dict[str, Any]]) -> list[str]:
    lists = [r for r in known if r["verdict"] == "list"]
    with_right = sum(any(m is r["answer"] for m in r["options"]) for r in lists)
    first = sum(r["place"] == 1 for r in known)
    return [
        "## Summary",
        "",
        "Both methods search the same 60 notes for the same questions. Keyword search is BM25 with its usual settings, and "
        "it shows its best match whenever a word is shared.",
        "",
        f"| For the {len(known)} questions with an answer | Suraksha, with Param 2 | Keyword search (BM25) |",
        "|---|:---:|:---:|",
        f"| ✅ Showed the right note | **{tally(known, 'verdict', 'right')}** | {tally(known, 'keyword_verdict', 'right')} |",
        f"| 🟡 Asked “is it one of these?” | {tally(known, 'verdict', 'list')} | it can't ask |",
        f"| ⚪ Showed nothing | {tally(known, 'verdict', 'held')} | {tally(known, 'keyword_verdict', 'held')} |",
        f"| ❌ Showed a wrong note | **{tally(known, 'verdict', 'wrong')}** | {tally(known, 'keyword_verdict', 'wrong')} |",
        "",
        f"Param 2 ranked the right note first for **{first} of {len(known)}** questions. The product is more careful than "
        f"that, and asks when the match isn't clear. The right note was on {with_right} of the {len(lists)} short lists.",
        "",
        f"| For the {len(unknown)} questions nobody had answered | Suraksha, with Param 2 | Keyword search (BM25) |",
        "|---|:---:|:---:|",
        f"| ⚪ Said it doesn't know | **{tally(unknown, 'verdict', 'held')}** | {tally(unknown, 'keyword_verdict', 'held')} |",
        f"| 🟡 Asked “is it one of these?” | {tally(unknown, 'verdict', 'list')} | it can't ask |",
        f"| ❌ Showed a note as if it were the answer | **{tally(unknown, 'verdict', 'wrong')}** "
        f"| {tally(unknown, 'keyword_verdict', 'wrong')} |",
        "",
        "**Reading the tables.** The number in brackets is the cosine similarity of the note shown, or of the best match. "
        "Notes appear here in English so the page is easy to follow. The product shows them in the words they were written "
        "in. The English meanings were added by an AI for readers, and play no part in the scoring. On a short list, the "
        "right note is in bold.",
        "",
    ]


def page(data: Any, found: list[dict[str, Any]], asked: list[dict[str, Any]], written: list[dict[str, Any]]) -> str:
    known, unknown = [r for r in found if r["answer"]], [r for r in found if not r["answer"]]
    lines = [
        "# Test queries, and what the product returned",
        "",
        "This page lists **every** item in the held-out half of the test set, including the ones it got wrong. None of them "
        "was used to choose a cut-off. It is written by `python -m eval.run`, with the product's own code and real Param 2 "
        "vectors. The same data is in [`api/eval/test_queries.csv`](api/eval/test_queries.csv), and the method is in "
        "[EVALUATION.md](EVALUATION.md).",
        "",
        f"**Contents:** [Summary](#summary) · [{len(known)} questions with an answer](#questions-with-an-answer) · "
        f"[{len(unknown)} questions nobody had answered](#questions-nobody-had-answered) · "
        f"[{len(asked)} requests](#understanding-requests) · [{len(written)} care notes](#care-notes) · "
        f"[The {len(data.memories)} notes](#the-notes-it-searched)",
        "",
        *summary(known, unknown),
        "## Questions with an answer",
        "",
        f"{len(known) // 4} facts, each asked in four ways.",
        "",
    ]
    for number, (_, group) in enumerate(groupby(known, key=lambda r: r["answer"]["id"]), 1):
        rows = list(group)
        note = rows[0]["answer"]
        title = next(r["question"] for r in rows if r["language"] == "en")
        original = "" if note["language"] == "en" else f" ({cell(note['text'])})"
        lines += [
            f"### {number}. {title}",
            "",
            f"**The note, written in {NAMES[note['language']]}:** {english(note)}{original}",
            "",
            "| Asked in | Question | Suraksha, with Param 2 | Keyword search |",
            "|---|---|---|---|",
            *(f"| {NAMES[r['language']]} | {cell(r['question'])} | {returned(r)} | {by_keyword(r)} |" for r in rows),
            "",
        ]
    lines += [
        "## Questions nobody had answered",
        "",
        "The right thing to do is to say so. None of the notes answers these.",
        "",
        "| Asked in | Question | In English | Suraksha, with Param 2 | Keyword search |",
        "|---|---|---|---|---|",
        *(
            f"| {NAMES[r['language']]} | {cell(r['question'])} | {ENGLISH.get(r['question'], '')} | {returned(r)} "
            f"| {by_keyword(r)} |"
            for r in unknown
        ),
        "",
        "## Understanding requests",
        "",
        f"What she says is sorted into ten kinds of request. {tally(asked, 'verdict', 'right')} were understood, "
        f"{tally(asked, 'verdict', 'held')} made it ask what she meant, and {tally(asked, 'verdict', 'wrong')} were "
        "misunderstood. A misunderstood sentence can't change the medicine log, because every entry needs her tap.",
        "",
        "| Language | She said | In English | She meant | Suraksha understood |",
        "|---|---|---|---|---|",
    ]
    for r in asked:
        got = ASKED_FOR[r["understood"]] if r["understood"] else "not sure, so it asked her and offered help"
        lines.append(
            f"| {NAMES[r['language']]} | {cell(r['text'])} | {ENGLISH.get(r['text'], '')} | {ASKED_FOR[r['label']]} "
            f"| {MARK[r['verdict']]} {got} |"
        )
    fits = [n for n in written if n["means"]]
    lines += [
        "",
        "## Care notes",
        "",
        "A helper writes freely, and the product offers fixed sentences to choose from. The right sentence was offered for "
        f"{sum(n['verdict'] == 'right' for n in fits)} of {len(fits)} notes, and ranked first for "
        f"{sum(n['first'] for n in fits)}. A sentence and its opposite are always offered together, because their vectors "
        "are close. The right one is in bold.",
        "",
        "| Language | The helper wrote | Right sentence | Sentences offered, best first |",
        "|---|---|---|---|",
    ]
    for n in written:
        options = "; ".join(f"**{s['en-IN']}**" if s["id"] == n["care_id"] else s["en-IN"] for s in n["offered"])
        means = n["means"]["en-IN"] if n["means"] else f"None fits: “{ENGLISH.get(n['text'], n['text'])}”"
        lines.append(
            f"| {NAMES[n['language']]} | {cell(n['text'])} | {means} "
            f"| {MARK[n['verdict']]} {options or 'Nothing offered. Her own words are kept'} |"
        )
    lines += [
        "",
        "## The notes it searched",
        "",
        "Every question above was compared with all of these. Some are close to a right answer on purpose.",
        "",
        "<details>",
        f"<summary><b>Show the {len(data.memories)} notes</b></summary>",
        "",
        "| Written in | Note | In English |",
        "|---|---|---|",
        *(
            f"| {NAMES[m['language']]} | {cell(m['text'])} | {'' if m['language'] == 'en' else ENGLISH[m['id']]} |"
            for m in data.memories
        ),
        "",
        "</details>",
        "",
    ]
    return "\n".join(lines)


# ---- the spreadsheet -----------------------------------------------------------------------------

RESULT = {
    "right": "right note",
    "list": "asked: is it one of these?",
    "held": "nobody has told me",
    "wrong": "wrong note",
}
COLUMNS = (
    "test",
    "language",
    "query",
    "english",
    "expected",
    "product_result",
    "product_returned",
    "product_returned_english",
    "score",
    "keyword_result",
    "keyword_returned",
    "keyword_returned_english",
)


def sheet(found: list[dict[str, Any]], asked: list[dict[str, Any]], written: list[dict[str, Any]]) -> list[dict[str, Any]]:
    def row(test: str, item: dict[str, Any], query: str, **more: Any) -> dict[str, Any]:
        return {
            "test": test,
            "language": NAMES[item["language"]],
            "query": query,
            "english": ENGLISH.get(query, ""),
            **more,
        }

    rows = [
        row(
            "question with an answer" if r["answer"] else "question nobody had answered",
            r,
            r["question"],
            expected=r["answer"]["text"] if r["answer"] else "nobody has told me",
            product_result=RESULT[r["verdict"]],
            product_returned=" / ".join(m["text"] for m in ([r["shown"]] if r["shown"] else r["options"])),
            product_returned_english=" / ".join(english(m) for m in ([r["shown"]] if r["shown"] else r["options"])),
            score=f"{r['score']:.3f}",
            keyword_result="nothing found" if r["keyword_verdict"] == "held" else RESULT[r["keyword_verdict"]],
            keyword_returned=r["keyword"]["text"] if r["keyword"] else "",
            keyword_returned_english=english(r["keyword"]) if r["keyword"] else "",
        )
        for r in found
    ]
    rows += [
        row(
            "request",
            r,
            r["text"],
            expected=ASKED_FOR[r["label"]],
            product_result={"right": "understood", "held": "asked her", "wrong": "misunderstood"}[r["verdict"]],
            product_returned=ASKED_FOR[r["understood"]] if r["understood"] else "which did you mean?",
        )
        for r in asked
    ]
    rows += [
        row(
            "care note",
            n,
            n["text"],
            expected=n["means"]["en-IN"] if n["means"] else "nothing fits",
            product_result="nothing offered" if not n["offered"] else "offered" if n["verdict"] == "right" else "not offered",
            product_returned=" / ".join(s["en-IN"] for s in n["offered"]),
        )
        for n in written
    ]
    return rows


def write(data: Any, v: Any, cut: calibration.CutOffs) -> None:
    found, asked, written = searches(data, v, cut), requests(data, v, cut), care(data, v, cut)
    PAGE.write_text(page(data, found, asked, written), encoding="utf-8", newline="\n")
    # The byte order mark lets spreadsheet programs read the Hindi and Kannada.
    with SHEET.open("w", encoding="utf-8-sig", newline="") as file:
        out = csv.DictWriter(file, COLUMNS, restval="", lineterminator="\n")
        out.writeheader()
        out.writerows(sheet(found, asked, written))
