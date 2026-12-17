"""Write MODEL_CALLS.md, the results chart and the generated parts of README.md.   python -m scripts.write_docs

Numbers and the list of model calls are copied from the evaluation and the code, never typed by hand.
tests/test_docs.py fails if either page is out of date.
"""

from __future__ import annotations

import json
from pathlib import Path

from eval.run import RESULTS, pct
from param2.purposes import PURPOSES

ROOT = Path(__file__).resolve().parents[2]
CALLS_PAGE, README = ROOT / "MODEL_CALLS.md", ROOT / "README.md"
CHART = ROOT / "docs" / "images" / "results.svg"

#: Question language > note language. "hl" is Hindi typed in English letters.
GROUPS = {
    "Same language": ("en>en", "hi>hi", "kn>kn"),
    "Across languages": ("en>hi", "en>kn", "hi>en", "hi>kn", "kn>en", "kn>hi"),
    "Hindi in English letters": ("hl>en", "hl>hi", "hl>kn"),
}
#: The chart sits on its own light card, so it can be read on a light or a dark page.
INK = {
    "card": "#fffdf8",
    "text": "#2b1d17",
    "soft": "#65554c",
    "axis": "#ddd3c4",
    "param2": "#1a7f5a",
    "words": "#a8a29e",
}

TOP = """# Every model call

**Param 2 Embedding is the only AI model in this product.** There is no language model, speech model, re-ranker or
second embedding model, and no setting for one.

This page is generated from [`api/param2/purposes.py`](api/param2/purposes.py). The client refuses to send anything
whose purpose is not on this list, so the list is complete.

| Purpose | Used for | What is sent | When | Instruction |
|---|---|---|---|---|
"""

BOTTOM = """
## How a call is made

- One file talks to the model: [`api/param2/client.py`](api/param2/client.py). It sends `POST /v1/embeddings` with
  `model: param2-embedding`. Questions also carry the model card's query instruction; stored text carries none.
- Vectors are kept by a hash of the text, so the same sentence is not sent twice. When Amma asks Suraksha to forget
  something, its vector is deleted too.
- A short request that has no answer after 2.5 seconds is sent again (three times at most) and the first reply is used.
- If Param 2 cannot be reached, the product says so. It never falls back to another model.

## What never uses a model

Today's medicines, the fall question and the reading of her answer, the emergency card, privacy rules, reminders and
"the newest note wins" are ordinary code. Voice notes are recorded and played back, never transcribed.

## Check it yourself

- Open **How it works** (`/how/`) in the product: it lists live calls as they happen, with purpose and time, never words.
- `cd api && python -m pytest tests/test_no_hidden_models.py` searches the code for any other AI library or service.

AI coding tools (Claude Code) helped to write this code and its sample sentences. They are not part of the product.
"""


def calls_page() -> str:
    rows = (
        f"| `{name}` | {p.feature} | {p.what} | {p.when} | {f'“{p.instruction}”' if p.instruction else 'none'} |"
        for name, p in PURPOSES.items()
    )
    return TOP + "\n".join(rows) + "\n" + BOTTOM


def found_first(result: dict) -> dict[str, tuple[int, int]]:
    """Questions whose right note came first, as (how many, out of), for each kind of crossing and in all."""
    by = result["by_language"]
    rows = {
        name: (sum(round(by[k]["value"] * by[k]["n"]) for k in keys), sum(by[k]["n"] for k in keys))
        for name, keys in GROUPS.items()
    }
    return rows | {"All questions": tuple(sum(column) for column in zip(*rows.values(), strict=True))}


def chart() -> str:
    """The same two rows of numbers as the results table, drawn."""
    r, ink = json.loads(RESULTS.read_text(encoding="utf-8")), INK
    param2, words = found_first(r["param2"]), found_first(r["words"])
    left, full, band, top = 240, 520, 62, 70
    height = top + band * len(param2) + 12
    said = "; ".join(f"{n}: Param 2 {a}, word matching {words[n][0]}, of {total}" for n, (a, total) in param2.items())
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" viewBox="0 0 840 {height}" role="img" '
        f'aria-label="Share of questions where the right note ranked first. {said}" '
        'font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Noto Sans,Helvetica,Arial,sans-serif">',
        f'<rect x=".5" y=".5" width="839" height="{height - 1}" rx="12" fill="{ink["card"]}" stroke="{ink["axis"]}"/>',
    ]
    for x, name, colour in ((left, "Param 2 Embedding", ink["param2"]), (left + 178, "Word matching", ink["words"])):
        out.append(f'<rect x="{x}" y="23" width="12" height="12" rx="3" fill="{colour}"/>')
        out.append(f'<text x="{x + 20}" y="34" font-size="14" fill="{ink["soft"]}">{name}</text>')
    for row, (name, (hits, total)) in enumerate(param2.items()):
        y = top + band * row
        weight = 600 if name == "All questions" else 400
        out.append(
            f'<text x="{left - 16}" y="{y + 15}" font-size="15" font-weight="{weight}" text-anchor="end" '
            f'fill="{ink["text"]}">{name}</text>'
            f'<text x="{left - 16}" y="{y + 33}" font-size="12.5" text-anchor="end" fill="{ink["soft"]}">'
            f"{total} questions</text>"
        )
        for offset, count, colour in ((0, hits, ink["param2"]), (20, words[name][0], ink["words"])):
            w, at = round(full * count / total, 1), y + offset
            if w:  # rounded at the data end, square at the baseline
                out.append(f'<path d="M{left} {at}h{w - 4:.1f}q4 0 4 4v10q0 4 -4 4H{left}z" fill="{colour}"/>')
            out.append(
                f'<text x="{left + w + 10:.1f}" y="{at + 14}" font-size="14" font-weight="{600 if not offset else 400}" '
                f'fill="{ink["text"] if not offset else ink["soft"]}">{count / total:.0%}</text>'
            )
    out.append(f'<path d="M{left} {top - 8}V{height - 22}" stroke="{ink["axis"]}" stroke-width="1"/>')
    return "\n".join([*out, "</svg>", ""])


def results() -> str:
    r = json.loads(RESULTS.read_text(encoding="utf-8"))
    p, w, q, c = r["param2"], r["words"], r["requests"], r["notes"]
    rows = [
        ("**Right note ranked first**", p["first"], w["first"]),
        ("**Right note in the top three**", p["top3"], w["top3"]),
        ("She got the right note straight away", p["answered_right"], None),
        ("She got a short list to choose from", p["asked_her_to_pick"], None),
        ('It said "nobody has told me", although someone had', p["said_unknown"], None),
        ("A wrong note was shown to her", p["answered_wrong"], None),
        ('Said "I don\'t know", or asked, when nobody had told it', p["no_answer_refused"], None),
        ("Request understood correctly", q["right"], None),
        ("Help offered when she called for help", q["help_offered"], None),
        ("Right care sentence among those offered", c["offered"], None),
    ]
    return "\n".join(
        [
            "| Measure | Param 2 | Word matching | Test items |",
            "|---|:---:|:---:|:---:|",
            *(
                f"| {name} | **{pct(a, False)}** | {pct(b, False) if b else '–'} | {a['n']} |"  # noqa: RUF001
                for name, a, b in rows
            ),
        ]
    )


def calls() -> str:
    rows = [f"| `{name}` | {p.what} | {p.when} |" for name, p in PURPOSES.items()]
    return "\n".join(["| Purpose | What is sent | When |", "|---|---|---|", *rows])


def readme(text: str) -> str:
    for name, body in (("results", results()), ("calls", calls())):
        start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        before, rest = text.split(start)
        text = f"{before}{start}\n{body}\n{end}{rest.split(end)[1]}"
    return text


if __name__ == "__main__":
    CALLS_PAGE.write_text(calls_page(), encoding="utf-8", newline="\n")
    README.write_text(readme(README.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    CHART.write_text(chart(), encoding="utf-8", newline="\n")
    print("written: MODEL_CALLS.md, README.md, docs/images/results.svg")
