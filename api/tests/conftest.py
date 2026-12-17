"""Offline fixtures: in-memory DynamoDB, a frozen IST clock, a fake Param 2 and no network."""

from __future__ import annotations

import os
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

os.environ.update(
    {
        "AWS_ACCESS_KEY_ID": "testing",
        "AWS_SECRET_ACCESS_KEY": "testing",
        "AWS_DEFAULT_REGION": "us-east-1",
        "AWS_REGION": "us-east-1",
        "SURAKSHA_TABLE": "YaadTest",
        "SURAKSHA_VAPID_PRIVATE_KEY": "",
        "SURAKSHA_SECRET_NAME": "",
        "SURAKSHA_VAR_DIR": tempfile.mkdtemp(prefix="yaad-test-"),
        # Blank the real connection so no test can ever reach it, whatever api/.env says.
        "PARAM2_API_KEY": " ",
        "PARAM2_BASE_URL": " ",
        "PARAM2_MODEL": " ",
    }
)

import pytest
from moto import mock_aws

import table
import visitors
from core import clock
from param2 import client as param2
from policy import consent
from store import repo as repo_mod
from tests.fake_param2 import FakeParam2


@pytest.fixture(autouse=True)
def aws():
    with mock_aws():
        repo_mod.set_repo(repo_mod.Repo(table.create()))
        consent._cache.clear()
        visitors._active.clear()
        yield
        repo_mod.set_repo(None)


@pytest.fixture(autouse=True)
def frozen_clock():
    clock.set_now(datetime.fromisoformat("2026-12-17T10:00:00+05:30"))
    yield
    clock.set_now(None)


@pytest.fixture(autouse=True)
def model(tmp_path: Path) -> FakeParam2:
    fake = FakeParam2()
    cache = param2.VectorCache(tmp_path / "vectors.sqlite")
    param2.set_client(fake.client(cache))
    yield fake
    param2.set_client(None)
    cache.close()


@pytest.fixture
def repo() -> repo_mod.Repo:
    return repo_mod.get_repo()


@pytest.fixture
def seeded(repo) -> dict[str, Any]:
    profile = {"name": "Amma", "language": "hi-IN"}
    repo.put_profile("amma", profile)
    for m in [
        {"id": "rahul", "name": "Rahul", "relation": "son", "role": "child", "order": 1},
        {"id": "priya", "name": "Priya", "relation": "daughter", "role": "child", "order": 2},
        {"id": "sunita", "name": "Sunita aunty", "relation": "neighbour", "role": "neighbour", "order": 3},
        {"id": "ramesh", "name": "Ramesh", "relation": "society security", "role": "guard", "order": 0},
    ]:
        repo.put_member("amma", m)
    return profile


@pytest.fixture
def pushes(monkeypatch) -> list[dict[str, Any]]:
    sent: list[dict[str, Any]] = []

    async def fake_send(parent_id: str, audience: str, payload: dict[str, Any]) -> dict[str, Any]:
        sent.append({"audience": audience, **payload})
        return {"sent": 1, "failed": 0}

    from notify import push

    monkeypatch.setattr(push, "send", fake_send)
    return sent
