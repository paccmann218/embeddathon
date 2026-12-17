"""Write MODEL_CALLS.md and the generated parts of README.md.   python -m scripts.write_docs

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


def results() -> str:
    r = json.loads(RESULTS.read_text(encoding="utf-8"))
    p, w, q, c = r["param2"], r["words"], r["requests"], r["notes"]
    return "\n".join(
        [
            "| Measure | Param 2 | Word matching (our earlier version) |",
            "|---|---|---|",
            f"| Right note ranked first | **{pct(p['first'], False)}** | {pct(w['first'], False)} |",
            f"| Right note in the top three | **{pct(p['top3'], False)}** | {pct(w['top3'], False)} |",
            f"| She got the right note straight away | {pct(p['answered_right'], False)} | |",
            f"| She got a short list to choose from | {pct(p['asked_her_to_pick'], False)} | |",
            f'| It said "nobody has told me", although someone had | {pct(p["said_unknown"], False)} | |',
            f"| A wrong note shown to her | {pct(p['answered_wrong'], False)} | |",
            f'| Said "I don\'t know", or asked, when nobody had told it | {pct(p["no_answer_refused"], False)} | |',
            f"| Request understood correctly | {pct(q['right'], False)} | |",
            f"| Calls for help where help was offered | {pct(q['help_offered'], False)} | |",
            f"| Right care sentence among those offered | {pct(c['offered'], False)} | |",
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
    print("written: MODEL_CALLS.md, README.md")
