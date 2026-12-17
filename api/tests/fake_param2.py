"""A stand-in for Param 2, for tests only. It knows nothing about language.

Each text gets a fixed random direction, unless a test says which texts share a meaning. Nothing
outside tests/ may import this file (tests/test_no_hidden_models.py checks).
"""

from __future__ import annotations

import hashlib
import json

import httpx
import numpy as np

from param2.client import Param2Client, VectorCache

DIM = 256


def _direction(name: str) -> np.ndarray:
    seed = int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], "big")
    vec = np.random.default_rng(seed).standard_normal(DIM)
    return vec / np.linalg.norm(vec)


class FakeParam2:
    def __init__(self) -> None:
        self.meanings: dict[str, list[tuple[str, float]]] = {}
        self.requests: list[dict] = []
        self.fail_with: list[int] = []

    def means(self, meaning: str, *texts: str, closeness: float = 0.95) -> None:
        for text in texts:
            self.meanings.setdefault(" ".join(text.split()), []).append((meaning, closeness))

    def vector(self, text: str) -> np.ndarray:
        own = _direction(f"text:{text}")
        known = self.meanings.get(text)
        if not known:
            return own
        total = sum(weight * _direction(f"meaning:{m}") for m, weight in known)
        rest = max(0.0, 1 - sum(w * w for _, w in known)) ** 0.5
        vec = total + rest * own
        return vec / np.linalg.norm(vec)

    def handle(self, request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        self.requests.append({"url": str(request.url), "headers": dict(request.headers), "body": body})
        if self.fail_with:
            return httpx.Response(self.fail_with.pop(0), json={"error": "nope"})
        data = [{"index": i, "embedding": self.vector(t).tolist()} for i, t in enumerate(body["input"])]
        return httpx.Response(200, json={"data": data[::-1]})  # out of order on purpose

    def client(self, cache: VectorCache | None = None, **overrides) -> Param2Client:
        options = {
            "base_url": "https://param2.test/v1",
            "api_key": "test-key",
            "model": "param2",
            "cache": cache,
            "transport": httpx.MockTransport(self.handle),
            **overrides,
        }
        return Param2Client(**options)
