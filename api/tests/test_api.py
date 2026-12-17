import pytest
from fastapi.testclient import TestClient

import app as app_module


@pytest.fixture
def client(monkeypatch, pushes):
    monkeypatch.setenv("SURAKSHA_IN_MEMORY", "0")  # the test fixtures already provide the table
    with TestClient(app_module.app) as c:
        c.headers["x-visitor"] = c.post("/demo/start").json()["visitor"]
        yield c


def test_a_stranger_without_a_copy_gets_nothing(client):
    for bad in ["", "amma", "v" + "0" * 32]:
        assert client.get("/state", headers={"x-visitor": bad}).status_code == 404
    assert client.get("/state", headers={"x-as": "somebody"}).status_code == 403


def test_each_screen_gets_only_its_own_things(client):
    assert len(client.get("/state").json()["medicines"]) == 2
    family = client.get("/state", headers={"x-as": "rahul"}).json()
    assert "medicines" not in family and family["questions"] == []
    assert client.post("/say", json={"text": "hi"}, headers={"x-as": "rahul"}).status_code == 403
    assert client.get("/rules", headers={"x-as": "lakshmi"}).status_code == 403


def test_private_memories_stay_private(client):
    hers = client.get("/memories").json()
    family = client.get("/memories", headers={"x-as": "rahul"}).json()
    assert any(m["visibility"] == "hers" for m in hers)
    assert family and all(m["visibility"] == "shared" for m in family)


def test_a_medicine_is_recorded_by_a_tap(client):
    first = client.get("/state").json()["medicines"][0]
    out = client.post(f"/medicines/{first['id']}/taken").json()
    assert out["medicines"][0]["taken"] and out["reply"]["key"] == "medicine_saved"
    assert client.post("/medicines/nope/taken").status_code == 404


def test_a_care_note_is_readable_in_three_languages(client):
    body = {"care_id": "skipped_lunch"}
    memory = client.post("/care/notes", json=body, headers={"x-as": "lakshmi", "x-language": "kn-IN"}).json()["memory"]
    assert memory["in_languages"]["en-IN"] == "She did not eat lunch."
    assert memory["text"] == memory["in_languages"]["kn-IN"]


def test_a_new_rule_takes_effect_at_once(client):
    seen = {"x-as": "rahul"}
    assert any(m["category"] == "health" for m in client.get("/memories", headers=seen).json())
    rules = client.post("/rules", json={"topic": "health"}).json()
    assert not any(m["category"] == "health" for m in client.get("/memories", headers=seen).json())
    client.delete(f"/rules/{rules['hers'][0]['id']}")
    assert any(m["category"] == "health" for m in client.get("/memories", headers=seen).json())


def test_when_param2_is_missing_it_says_so(client, model):
    from param2 import client as param2

    param2.set_client(model.client(base_url="", model=""))
    out = client.post("/say", json={"text": "कुछ नया"})
    assert out.status_code == 503 and out.json()["error"] == "param2_not_connected"


def test_the_public_call_log_lists_every_purpose(client):
    body = client.get("/model-calls").json()
    assert body["model"] == "Param 2 Embedding" and "memory.ask" in body["purposes"]
    assert "Amma" not in str(body["recent"])


def test_limits(client):
    assert client.post("/say", json={"text": "x" * 501}).status_code == 422
    codes = [client.post("/remember", json={"text": f"note {i}"}).status_code for i in range(31)]
    assert codes[0] == 200 and codes[-1] == 429
