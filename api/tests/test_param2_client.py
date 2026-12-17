import asyncio

import httpx
import numpy as np
import pytest

from param2 import client as param2
from param2.client import Param2Client, Param2Error, Param2NotConnected, VectorCache, shorten
from param2.purposes import RETRIEVE


@pytest.fixture(autouse=True)
def no_waiting(monkeypatch):
    async def instant(_):
        return None

    monkeypatch.setattr(param2.asyncio, "sleep", instant)


async def test_rows_come_back_in_order_and_unit_length(model):
    client = model.client()
    vectors = await client.embed(["एक", "two", "ಮೂರು"], purpose="memory.store")
    for row, text in zip(vectors, ["एक", "two", "ಮೂರು"], strict=True):
        assert row @ model.vector(text) == pytest.approx(1, abs=1e-5)
    assert np.allclose(np.linalg.norm(vectors, axis=1), 1)


async def test_only_questions_carry_the_instruction(model):
    client = model.client()
    await client.embed(["where is the key"], purpose="memory.ask")
    await client.embed(["the key is here"], purpose="memory.store")
    assert model.requests[0]["body"]["instruction"] == RETRIEVE
    assert "instruction" not in model.requests[1]["body"]


async def test_prefix_mode_follows_the_model_card(model):
    await model.client(instruction_mode="prefix").embed(["key?"], purpose="memory.ask")
    assert model.requests[0]["body"]["input"] == [f"{RETRIEVE}: key?"]


async def test_the_same_text_is_sent_once(model, tmp_path):
    client = model.client(VectorCache(tmp_path / "c.sqlite"))
    await client.embed(["a", "a", "b"], purpose="memory.store")
    await client.embed(["a", "b"], purpose="memory.store")
    assert [r["body"]["input"] for r in model.requests] == [["a", "b"]]
    assert client.totals == {"calls": 1, "texts_sent": 2, "texts_cached": 3}


async def test_forgetting_removes_the_vector(model, tmp_path):
    client = model.client(VectorCache(tmp_path / "c.sqlite"))
    await client.embed(["secret"], purpose="memory.store")
    client.forget_text("secret")
    await client.embed(["secret"], purpose="memory.store")
    assert len(model.requests) == 2


async def test_unlisted_calls_are_refused(model):
    with pytest.raises(ValueError, match="unlisted model call"):
        await model.client().embed(["x"], purpose="something.sneaky")


async def test_the_log_holds_no_words(model):
    client = model.client()
    await client.embed(["my private words"], purpose="memory.store")
    assert "private" not in str(client.recent_calls())


async def test_not_connected_says_so_and_sends_nothing(model):
    client = model.client(base_url="", model="")
    assert not client.connected
    with pytest.raises(Param2NotConnected):
        await client.embed(["x"], purpose="memory.store")
    assert model.requests == []


async def test_a_busy_server_is_retried_but_a_bad_key_is_not(model):
    model.fail_with = [503, 429]
    await model.client().embed(["x"], purpose="memory.store")
    assert len(model.requests) == 3
    model.requests.clear()
    model.fail_with = [401]
    with pytest.raises(Param2NotConnected):
        await model.client().embed(["y"], purpose="memory.store")
    assert len(model.requests) == 1


async def test_a_stalled_request_is_asked_again_and_the_first_answer_wins(model):
    seen = 0

    async def stalls_once(request):
        nonlocal seen
        seen += 1
        if seen == 1:
            await asyncio.Event().wait()
        return model.handle(request)

    client = model.client(transport=httpx.MockTransport(stalls_once), patience_s=0.01)
    async with asyncio.timeout(5):
        vectors = await client.embed(["x"], purpose="memory.store")
    assert seen == 2 and vectors.shape[0] == 1


async def test_the_connection_is_reused(model):
    client = model.client()
    await client.embed(["a"], purpose="memory.store")
    first = client._http
    await client.embed(["b"], purpose="memory.store")
    assert client._http is first
    await client.aclose()
    assert first.is_closed


async def test_a_short_reply_is_an_error_not_a_wrong_answer():
    transport = httpx.MockTransport(lambda _: httpx.Response(200, json={"data": [{"index": 0, "embedding": [1.0, 0.0]}]}))
    client = Param2Client(base_url="https://param2.test/v1", api_key="k", model="m", transport=transport)
    with pytest.raises(Param2Error):
        await client.embed(["a", "b"], purpose="memory.store")


def test_the_key_never_travels_unencrypted():
    with pytest.raises(ValueError, match="https"):
        Param2Client(base_url="http://example.com/v1", api_key="k", model="m")
    assert Param2Client(base_url="http://localhost:8000/v1", api_key="", model="m").connected


def test_shortened_vectors_stay_unit_length():
    vectors = np.random.default_rng(0).standard_normal((3, 2048)).astype(np.float32)
    assert np.allclose(np.linalg.norm(shorten(vectors, 256), axis=1), 1, atol=1e-5)
