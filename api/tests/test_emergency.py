import pytest

import emergency
import visitors
from agents.fall import reads_as_okay
from core import clock
from memory import store
from store.repo import get_repo

RAHUL = ("Family", "rahul")


@pytest.mark.parametrize("words", ["मैं ठीक हूँ", "ನಾನು ಚೆನ್ನಾಗಿದ್ದೇನೆ", "I'm fine", "haan theek hoon"])
def test_clearly_fine(words):
    assert reads_as_okay(words)


@pytest.mark.parametrize(
    "words", ["", "उठ नहीं पा रही", "पैर में दर्द है", "ನೋವು ಆಗ್ತಿದೆ", "ಏಳಲು ಆಗ್ತಿಲ್ಲ", "I can't get up", "hmm", "ठीक नहीं हूँ"]
)
def test_anything_else_brings_family(words):
    assert not reads_as_okay(words)


@pytest.fixture
async def home(pushes):
    return await visitors.start()


async def test_she_is_asked_first_and_nobody_is_told_if_she_is_fine(home, pushes, model):
    before = len(model.requests)
    reply = await emergency.possible_fall(home, language="hi-IN", source="t")
    assert reply["key"] == "fall_ask"
    assert (await emergency.answer(home, "मैं ठीक हूँ", language="hi-IN"))["key"] == "fall_ok"
    assert not [p for p in pushes if p["type"] == "emergency"]
    assert len(model.requests) == before  # no model anywhere in this path


async def test_silence_tells_family_once_after_two_minutes(home, pushes):
    await emergency.possible_fall(home, language="hi-IN", source="t")
    await emergency.sweep(home)
    assert not [p for p in pushes if p["type"] == "emergency"]
    clock.set_now(clock.now() + emergency.timedelta(minutes=2))
    await emergency.sweep(home)
    await emergency.sweep(home)
    assert sorted(p["audience"] for p in pushes if p["type"] == "emergency") == ["priya", "rahul"]


async def test_the_card_shows_confirmed_facts_and_never_guesses(home):
    memory = next(m for m in store.visible_to(home, RAHUL) if "पेनिसिलिन" in m["text"])
    emergency.confirm(home, "allergies", memory["id"], RAHUL)
    lines = {line["field"]: line for line in emergency.card(home, RAHUL)["lines"]}
    assert lines["allergies"]["status"] == "confirmed" and "पेनिसिलिन" in lines["allergies"]["memory"]["text"]
    assert lines["spare_key"]["status"] == "not_recorded"
    store.forget(home, memory["id"], principal=("Parent", home))
    lines = {line["field"]: line for line in emergency.card(home, RAHUL)["lines"]}
    assert lines["allergies"]["status"] == "not_recorded"


async def test_suggestions_never_include_what_she_keeps_private(home, model):
    bangles = next(m for m in get_repo().list_memories(home) if "चूड़ियाँ" in m["text"])
    model.means("key", emergency.QUESTIONS["spare_key"], bangles["text"])
    shown = await emergency.suggest(home, RAHUL)
    assert bangles["id"] not in [m["id"] for m in shown["spare_key"]]


async def test_the_address_is_shared_only_once_it_is_an_emergency(home):
    assert emergency.card(home, RAHUL)["address"] is None
    await emergency.tell_family(home, language="hi-IN", reason="she asked for help")
    assert "Shanti" in emergency.card(home, RAHUL)["address"]
