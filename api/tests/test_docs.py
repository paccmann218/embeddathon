"""What the README says must match the code and the evaluation."""

import csv
import json
import re

import pytest

from eval import queries
from param2.purposes import PURPOSES
from scripts import write_docs
from tests.test_no_hidden_models import ROOT

FIX = "run: python -m scripts.write_docs"


def test_the_published_list_of_model_calls_is_up_to_date():
    assert write_docs.CALLS_PAGE.read_text(encoding="utf-8") == write_docs.calls_page(), FIX


def test_the_numbers_in_the_readme_come_from_the_evaluation():
    text = write_docs.README.read_text(encoding="utf-8")
    assert text == write_docs.readme(text), FIX


def test_the_results_chart_is_drawn_from_the_evaluation():
    assert write_docs.CHART.read_text(encoding="utf-8") == write_docs.chart(), FIX


def test_the_chart_and_the_table_agree():
    r = json.loads(write_docs.RESULTS.read_text(encoding="utf-8"))
    for name in ("param2", "words", "keywords"):
        hits, total = write_docs.found_first(r[name])["All questions"]
        assert total == r[name]["first"]["n"]
        assert hits / total == pytest.approx(r[name]["first"]["value"])


def test_the_list_of_test_queries_agrees_with_the_results():
    r = json.loads(write_docs.RESULTS.read_text(encoding="utf-8"))
    with queries.SHEET.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    known = [x for x in rows if x["test"] == "question with an answer"]
    unknown = [x for x in rows if x["test"] == "question nobody had answered"]
    asked = [x for x in rows if x["test"] == "request"]

    def share(items, column, *values):
        return pytest.approx(sum(x[column] in values for x in items) / len(items))

    assert r["param2"]["answered_right"]["value"] == share(known, "product_result", "right note")
    assert r["param2"]["answered_wrong"]["value"] == share(known, "product_result", "wrong note")
    assert r["keywords"]["first"]["value"] == share(known, "keyword_result", "right note")
    assert r["keywords"]["answered_wrong"]["value"] == share(known, "keyword_result", "wrong note")
    assert r["keywords"]["no_answer_refused"]["value"] == share(unknown, "keyword_result", "nothing found")
    held = share(unknown, "product_result", "nobody has told me", "asked: is it one of these?")
    assert r["param2"]["no_answer_refused"]["value"] == held
    assert r["requests"]["right"]["value"] == share(asked, "product_result", "understood")


def test_the_example_settings_hold_names_only():
    lines = (ROOT / "api" / ".env.example").read_text(encoding="utf-8").splitlines()
    assert [x for x in lines if x and not x.startswith("#") and not re.fullmatch(r"[A-Z0-9_]+=", x)] == []


def test_every_listed_purpose_is_really_used():
    code = "".join(
        p.read_text(encoding="utf-8")
        for p in (ROOT / "api").rglob("*.py")
        if not {".venv", "tests"} & set(p.parts) and p.name != "purposes.py"
    )
    assert [name for name in PURPOSES if f'"{name}"' not in code] == []


def test_links_between_documents_work():
    for page in ROOT.glob("*.md"):
        text = page.read_text(encoding="utf-8")
        for link in re.findall(r"\]\((?!http)([^)#]+)\)|(?:src|srcset|href)=\"(?!http)([^\"#]+)\"", text):
            link = "".join(link)
            assert (ROOT / link).exists(), f"{page.name} links to {link}"
