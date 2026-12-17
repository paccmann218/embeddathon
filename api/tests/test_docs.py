"""What the README says must match the code and the evaluation."""

import re

from param2.purposes import PURPOSES
from scripts import write_docs
from tests.test_no_hidden_models import ROOT

FIX = "run: python -m scripts.write_docs"


def test_the_published_list_of_model_calls_is_up_to_date():
    assert write_docs.CALLS_PAGE.read_text(encoding="utf-8") == write_docs.calls_page(), FIX


def test_the_numbers_in_the_readme_come_from_the_evaluation():
    text = write_docs.README.read_text(encoding="utf-8")
    assert text == write_docs.readme(text), FIX


def test_every_listed_purpose_is_really_used():
    code = "".join(
        p.read_text(encoding="utf-8")
        for p in (ROOT / "api").rglob("*.py")
        if not {".venv", "tests"} & set(p.parts) and p.name != "purposes.py"
    )
    assert [name for name in PURPOSES if f'"{name}"' not in code] == []


def test_links_between_documents_work():
    for page in ROOT.glob("*.md"):
        for link in re.findall(r"\]\((?!http)([^)#]+)\)", page.read_text(encoding="utf-8")):
            assert (ROOT / link).exists(), f"{page.name} links to {link}"
