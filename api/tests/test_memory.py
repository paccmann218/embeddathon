import numpy as np
import pytest

from core.errors import Forbidden
from memory import questions, rank, recall, store
from memory.calibration import CutOffs

AMMA = ("Parent", "amma")
RAHUL = ("Family", "rahul")


async def note(text, *, by="rahul", visibility="shared", at="2026-12-10T04:00:00Z", **extra):
    return await store.remember(
        "amma",
        text,
        said_by=by,
        said_by_name=by.title(),
        visibility=visibility,
        language="en-IN",
        source="t",
        created_at=at,
        **extra,
    )


async def test_a_hindi_question_finds_an_english_note(seeded, model):
    model.means("gas book", "गैस की किताब कहाँ है?", "The gas book is in the second drawer.")
    await note("The gas book is in the second drawer.")
    await note("Aarav's exams start in March.")
    found = await recall.recall("गैस की किताब कहाँ है?", store.visible_to("amma", AMMA))
    assert found.status == "found" and "second drawer" in found.best.memory["text"]
    # Suraksha's earlier word matching cannot do this: the two sentences share no words.
    assert rank.overlap("गैस की किताब कहाँ है?", "The gas book is in the second drawer.") == 0


async def test_it_says_when_nobody_has_told_it(seeded):
    await note("Aarav's exams start in March.")
    assert (await recall.recall("गैस की किताब कहाँ है?", store.visible_to("amma", AMMA))).status == "unknown"
    assert (await recall.recall("anything", [])).status == "unknown"


async def test_the_newest_note_about_the_same_thing_wins(seeded, model):
    old, new = "The key is with Sunita.", "The key is now with Meena."
    model.means("key", "where is the key", old, new)
    await note(new, at="2026-12-12T04:00:00Z")
    await note(old, at="2026-12-01T04:00:00Z")
    found = await recall.recall("where is the key", store.visible_to("amma", AMMA))
    assert found.best.memory["text"] == new and found.why()["replaced"] == old


def test_between_the_cutoffs_it_asks_rather_than_guesses():
    cut = CutOffs(answer=0.7, maybe=0.5, lead=0.1)
    vectors = {"a": np.array([1.0, 0.0]), "b": np.array([0.0, 1.0])}

    def two(first, second):
        matches = [recall.Match({"id": "a", "text": "x"}, first), recall.Match({"id": "b", "text": "y"}, second)]
        return recall.decide(matches, vectors, cut).status

    assert two(0.75, 0.74) == "found"  # strong enough on its own
    assert two(0.60, 0.45) == "found"  # weaker, but well ahead of anything else
    assert two(0.60, 0.55) == "unsure"  # too close to call
    assert two(0.45, 0.10) == "unknown"
    alone = [recall.Match({"id": "a", "text": "x"}, 0.6)]
    assert recall.decide(alone, vectors, cut).status == "unsure"  # nothing to compare it with


async def test_family_never_sees_what_she_keeps_to_herself(seeded):
    await note("My bangles are in the locker.", by="parent", visibility="hers")
    await note("Her knee hurts.", by="lakshmi", category="health")
    assert [m["text"] for m in store.visible_to("amma", RAHUL)] == ["Her knee hurts."]
    assert len(store.visible_to("amma", AMMA)) == 2


async def test_her_health_rule_hides_health_notes_from_search(seeded):
    from policy import consent

    await note("Her knee hurts.", by="lakshmi", category="health")
    rule = consent.propose_rule("amma", audience="rahul", topic="health", except_emergency=True, language="en-IN", source="t")
    consent.confirm_rule("amma", rule["id"], True)
    assert store.visible_to("amma", RAHUL) == []
    assert len(store.visible_to("amma", ("Family", "priya"))) == 1


async def test_forgetting_removes_the_words_and_the_vector(seeded, repo, model):
    memory = await note("Forget this please.")
    with pytest.raises(Forbidden):
        store.forget("amma", memory["id"], principal=("Family", "priya"))
    store.forget("amma", memory["id"], principal=AMMA)
    assert store.visible_to("amma", AMMA) == []
    assert repo.get_memory("amma", memory["id"])["text"] == ""
    sent = len(model.requests)
    await note("Forget this please.")
    assert len(model.requests) == sent + 1  # the vector really was gone


async def test_a_short_answer_is_read_with_its_question_and_forgotten_with_it(seeded, model, repo):
    memory = await note("Second drawer.", answers="Where is the gas book?")
    assert store.meaning(memory) == "Where is the gas book? Second drawer." and memory["text"] == "Second drawer."
    store.forget("amma", memory["id"], principal=AMMA)
    left = repo.get_memory("amma", memory["id"])
    assert not left["text"] and not left.get("answers")
    sent = len(model.requests)
    await note("Second drawer.", answers="Where is the gas book?")
    assert len(model.requests) == sent + 1


@pytest.mark.parametrize("text", ["I will come on Saturday.", "मैं शनिवार को आऊँगी।", "ಶನಿವಾರ ಬರುತ್ತೇನೆ.", "My train is at six."])
def test_a_note_that_says_i_is_read_with_the_persons_name(text):
    said = {"text": text, "said_by": "priya", "said_by_name": "Priya"}
    assert store.meaning(said) == f"Priya: {text}"
    assert store.meaning({**said, "said_by": "parent"}) == text


def test_other_notes_are_read_as_they_are():
    for text in ("The main switch is in the hall.", "It is raining.", "मैदान बंद है।", "ಅವರು ಊಟ ಮಾಡಿದರು."):
        assert store.meaning({"text": text, "said_by": "priya", "said_by_name": "Priya"}) == text


async def test_the_same_question_in_other_words_is_counted(seeded, model):
    asked = ["where is the gas book", "गैस की किताब?", "gas ki kitab kahan hai"]
    model.means("gas book", *asked)
    counts = [(await questions.record("amma", q, language="hi-IN", answered_by=None))["times_this_week"] for q in asked]
    assert counts == [1, 2, 3]
    assert (await questions.record("amma", "who won the match", language="en-IN", answered_by=None))["times_this_week"] == 1
