"""The evaluation's own arithmetic, checked with the stand-in. These are not results."""

import numpy as np
import pytest

from eval import run
from eval.keywords import KeywordSearch


@pytest.fixture(scope="module")
def data():
    return run.Data()


def test_the_set_is_what_the_report_says(data):
    assert len(data.memories) == 60 and len(data.questions) == 160
    assert sum(q["answer"] is None for q in data.questions) == 40
    assert len(data.requests) == 64 and len(data.notes) == 36


def test_no_fact_is_in_both_halves(data):
    dev, test = data.half(data.questions, "dev"), data.half(data.questions, "test")
    assert len(dev) + len(test) == 160
    assert not {q["answer"] for q in dev if q["answer"]} & {q["answer"] for q in test if q["answer"]}
    for half in (dev, test):
        assert sum(q["answer"] is None for q in half) == 20


def test_best_cut_separates_two_groups():
    assert 0.3 < run.best_cut(np.array([0.7, 0.8, 0.9]), np.array([0.1, 0.2, 0.3])) < 0.7


def test_intervals_contain_the_value():
    s = run.share([True] * 8 + [False] * 2)
    assert s["low"] <= s["value"] == 0.8 <= s["high"] and run.share([])["value"] is None


async def test_the_whole_report_runs_and_is_repeatable(data, model, tmp_path, monkeypatch):
    by_answer = {}
    for q in data.questions:
        if q["answer"]:
            by_answer.setdefault(q["answer"], []).append(q["text"])
    for m in data.memories:
        model.means(m["id"], m["text"], *by_answer.get(m["id"], []), closeness=0.9)
    monkeypatch.setattr(run.config, "RECORDED_VECTORS", tmp_path / "recorded.sqlite")
    monkeypatch.setattr(run, "RESULTS", tmp_path / "results.json")
    await run.record(data)
    before = len(model.requests)
    first, second = await run.score(data), await run.score(data)
    assert len(model.requests) == before  # scoring never calls the model
    assert first == second
    assert first["param2"]["first"]["value"] == 1.0  # the stand-in was told every answer
    text = run.report(first)
    assert "Right memory first" in text and "no data" not in text


def test_keyword_search_finds_shared_words_and_nothing_else():
    engine = KeywordSearch(
        [
            {"id": "a", "text": "The spare key is with Mrs. Iyer."},
            {"id": "b", "text": "The key to the shed is lost. Ask for the shed key."},
            {"id": "c", "text": "घर की चाबी"},
        ]
    )
    assert [m["id"] for m in engine.search("Where is the shed key?")] == ["b", "a"]
    assert engine.search("दूसरी चाबी कहाँ है?")[0]["id"] == "c"
    assert engine.search("When is dinner?") == []
