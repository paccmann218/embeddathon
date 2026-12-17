import base64

import pytest

import medicines
import turn
import visitors
from core.errors import Conflict, Forbidden
from memory import questions, store
from store.repo import get_repo
from understand import intents

HI = "hi-IN"


@pytest.fixture
async def home(model, pushes):
    """One visitor's copy of the sample story, with example sentences grouped by label."""
    for label, sentences in intents.examples().items():
        model.means(f"intent:{label}", *sentences, closeness=0.9)
    return await visitors.start()


def says(model, label, *texts, about=None):
    for text in texts:
        model.means(f"intent:{label}", text, closeness=0.7)
        if about:
            model.means(about, text, closeness=0.7)


async def test_the_gas_book_story(home, model, pushes):
    first, later = "गैस की किताब कहाँ रखी है?", "गैस वाली कॉपी किधर है?"
    reply = "It is in the second drawer, under the bills."
    says(model, "ask_memory", first, later, about="gas book")
    # People answer briefly, so the answer is read together with the question it answers.
    model.means("gas book", f"{first} {reply}", closeness=0.95)

    out = await turn.on_text(home, first, language=HI)
    assert out["reply"]["key"] == "unknown" and "memory" not in out
    offer = out["offer"]
    assert offer["kind"] == "ask_family" and offer["member_id"] == "rahul"
    assert not [p for p in pushes if p["type"] == "memory_question"]  # nothing is shared before she says yes

    await questions.ask_family(home, offer["question_id"], "rahul")
    assert [p["audience"] for p in pushes if p["type"] == "memory_question"] == ["rahul"]
    again = await turn.on_text(home, later, language=HI)
    assert again["reply"]["key"] == "asked"  # he is not asked twice

    rahul = get_repo().get_member(home, "rahul")
    answer = {"text": reply, "language": "en-IN", "voice_note_id": "note1"}
    with pytest.raises(Forbidden):
        await questions.answer(home, offer["question_id"], member=get_repo().get_member(home, "priya"), **answer)
    await questions.answer(home, offer["question_id"], member=rahul, **answer)
    with pytest.raises(Conflict):
        await questions.answer(home, offer["question_id"], member=rahul, **answer)

    out = await turn.on_text(home, later, language=HI)
    assert out["reply"]["key"] == "found" and "राहुल" in out["reply"]["text"]
    assert out["memory"]["text"] == reply and out["memory"]["voice_note_id"] == "note1"
    assert out["why"]["status"] == "found"
    assert out["offer"]["kind"] == "pin"  # third time this week


async def test_taking_a_medicine_always_needs_her_tap(home, model):
    says(model, "medicine_taken", "गोली खा ली है मैंने")
    out = await turn.on_text(home, "गोली खा ली है मैंने", language=HI)
    assert out["offer"]["kind"] == "confirm_medicine"
    assert not any(m["taken"] for m in medicines.today(home))


async def test_did_i_take_it_is_answered_from_the_log(home, model):
    from proactive import reminders

    says(model, "medicine_question", "आज वाली ले ली थी क्या?")
    # A note that claims she took it must not matter.
    await store.remember(
        home, "She took it, I think.", said_by="rahul", said_by_name="Rahul", visibility="shared", language="en-IN", source="t"
    )
    out = await turn.on_text(home, "आज वाली ले ली थी क्या?", language=HI)
    assert [m["taken"] for m in out["medicines"]] == [False, False] and "memory" not in out
    reminders.mark_taken(home, medicines.today(home)[0]["id"], source="tap")
    out = await turn.on_text(home, "आज वाली ले ली थी क्या?", language=HI)
    assert [m["taken"] for m in out["medicines"]] == [True, False]


async def test_dose_questions_get_the_fixed_reply(home, model):
    says(model, "dose_question", "दो खा लूँ?")
    out = await turn.on_text(home, "दो खा लूँ?", language=HI)
    assert out["reply"]["key"] == "dose" and set(out) == {"reply", "understood", "maybe_help"}


async def test_an_unclear_request_is_asked_about(home):
    out = await turn.on_text(home, "कुछ भी", language=HI)
    assert out["reply"]["key"] == "which" and out["offer"]["kind"] == "ask_or_remember"


async def test_a_message_waits_for_her_yes_and_goes_to_whoever_she_named(home, model, pushes):
    says(model, "tell_family", "प्रिया को बोलो जल्दी आए")
    out = await turn.on_text(home, "प्रिया को बोलो जल्दी आए", language=HI)
    assert out["offer"] == {"kind": "send_message", "member_id": "priya", "text": "प्रिया को बोलो जल्दी आए"}
    assert not [p for p in pushes if p["type"] == "family_update"]


async def test_every_visitor_has_a_private_copy(home):
    other = await visitors.start()
    await turn.remember(home, "only in the first copy", language="en-IN")
    assert len(store.visible_to(home, ("Parent", home))) == len(store.visible_to(other, ("Parent", other))) + 1


def test_voice_notes_are_kept_as_recorded_and_checked():
    import voice_notes

    note = voice_notes.save("v1", base64.b64encode(b"rahul's voice").decode(), "audio/webm;codecs=opus")
    path, mime = voice_notes.load("v1", note)
    assert path.read_bytes() == b"rahul's voice" and mime == "audio/webm"
    for bad in [("aGk=", "text/html"), ("", "audio/webm"), ("%%%", "audio/webm")]:
        with pytest.raises(ValueError):
            voice_notes.save("v1", *bad)
