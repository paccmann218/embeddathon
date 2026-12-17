"""The guided tour must keep working after the event API closes, from the recorded vectors alone."""

import json

import pytest

import config
import turn
import visitors
from care import notes
from eval.run import TOUR, recorded_only
from memory import questions, recall, store
from param2 import client as param2
from store.repo import get_repo

WEB = config.API_ROOT.parent / "web" / "src"
HI = "hi-IN"


@pytest.fixture
def tour():
    return json.loads(TOUR.read_text(encoding="utf-8"))


@pytest.fixture
def no_connection():
    client = recorded_only()
    param2.set_client(client)
    assert not client.connected
    yield
    client.close_recorded()


def test_the_recorded_sentences_are_the_ones_on_the_website(tour):
    pages = "".join(p.read_text(encoding="utf-8") for p in WEB.rglob("*.tsx"))
    texts = [*tour["asks"], *tour["family_asks"], tour["answer"]["text"], *tour["helper_notes"]]
    assert [t for t in texts if f'"{t}"' not in pages] == []


async def test_the_gas_book_story_on_real_param2_vectors(tour, no_connection, pushes):
    home = await visitors.start()
    first, later = tour["asks"][:2]
    out = await turn.on_text(home, first, language=HI)
    assert out["reply"]["key"] == "unknown"
    await questions.ask_family(home, out["offer"]["question_id"], "rahul")
    rahul = get_repo().get_member(home, "rahul")
    reply = {"text": tour["answer"]["text"], "language": "en-IN", "voice_note_id": None}
    await questions.answer(home, out["offer"]["question_id"], member=rahul, **reply)
    out = await turn.on_text(home, later, language=HI)
    assert out["reply"]["key"] == "found" and out["memory"]["text"] == tour["answer"]["text"]


async def test_every_ready_made_question_on_real_vectors(tour, no_connection):
    home = await visitors.start()
    key_holder = set()
    for text in tour["asks"][2:]:
        out = await turn.on_text(home, text, language=HI)
        if text in (tour["asks"][2], tour["asks"][5], tour["asks"][8]):
            assert "medicines" in out, text
        else:
            assert out["reply"]["key"] in ("found", "found_self"), (text, out["why"])
            if text in (tour["asks"][3], tour["asks"][6], tour["asks"][9]):
                key_holder.add(out["memory"]["text"])
    assert len(key_holder) == 1  # the same answer whichever language she asks in


async def test_a_kannada_note_is_found_by_an_english_question(tour, no_connection):
    home = await visitors.start()
    found = await notes.suggest(tour["helper_notes"][0])
    ids = [s["id"] for s in found["suggestions"]]
    assert ids[0] == "skipped_lunch" and "had_lunch" in ids  # the opposite is always offered too
    chosen = notes.get("skipped_lunch")
    await store.remember(
        home,
        chosen["kn-IN"],
        said_by="lakshmi",
        said_by_name="Lakshmi",
        visibility="shared",
        language="kn-IN",
        source="care_note",
        category="health",
        care_id="skipped_lunch",
    )
    answer = await recall.recall(tour["family_asks"][0], store.visible_to(home, ("Family", "rahul")))
    assert answer.status == "found" and answer.best.memory["care_id"] == "skipped_lunch"
