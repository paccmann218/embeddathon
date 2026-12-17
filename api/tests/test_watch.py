import pytest

import pairing
import visitors
from core.errors import NotFound
from memory import questions, store
from proactive import channel
from store.repo import get_repo


@pytest.fixture(autouse=True)
def clean():
    pairing._codes.clear()
    pairing._tries.clear()


async def test_a_code_joins_the_watch_to_her_home_once(pushes):
    home = await visitors.start()
    code = pairing.code_for(home)
    assert len(code) == 6 and code.isdigit()
    assert pairing.redeem(code) == home
    with pytest.raises(NotFound):
        pairing.redeem(code)


async def test_a_new_code_replaces_the_old_one(pushes):
    home = await visitors.start()
    old, new = pairing.code_for(home), pairing.code_for(home)
    with pytest.raises(NotFound):
        pairing.redeem(old)
    assert pairing.redeem(new) == home


async def test_an_old_code_stops_working(pushes, monkeypatch):
    home = await visitors.start()
    code = pairing.code_for(home)
    later = pairing.time.monotonic() + pairing.LIFE_S + 1
    monkeypatch.setattr(pairing.time, "monotonic", lambda: later)
    with pytest.raises(NotFound):
        pairing.redeem(code)


def test_guessing_is_limited():
    for _ in range(pairing.TRIES_PER_MINUTE):
        with pytest.raises(NotFound):
            pairing.redeem("000000")
    with pytest.raises(visitors.TooFast):
        pairing.redeem("000000")


async def test_rahuls_answer_reaches_her_wrist_with_his_voice(pushes, model):
    home = await visitors.start()
    asked = await questions.record(home, "where is the gas book", language="en-IN", answered_by=None)
    await questions.ask_family(home, asked["id"], "rahul")
    rahul = get_repo().get_member(home, "rahul")
    await questions.answer(home, asked["id"], member=rahul, text="Second drawer.", language="en-IN", voice_note_id="n1")
    [message] = channel.claim(home, channel.PARENT_WATCH)
    assert message["body"] == "Second drawer." and message["data"]["voice_note_id"] == "n1"
    assert any(m["text"] == "Second drawer." for m in store.visible_to(home, ("Parent", home)))
