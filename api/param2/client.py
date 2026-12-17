"""The gateway to Param 2 Embedding. No other file in this repo calls a model.

- Every call names a purpose from `purposes.py` and is logged (what for, how many texts, how long).
  The log holds no text: what she said is hers.
- Vectors are cached by a hash of the text, so the same sentence is never sent twice. `forget_text`
  removes a vector when she asks Suraksha to forget something.
- If Param 2 is not connected, this raises. It never falls back to another model or to keywords.
"""

from __future__ import annotations

import asyncio
import hashlib
import sqlite3
import ssl
import threading
import time
from collections import deque
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import httpx
import numpy as np

import config
from core.errors import SurakshaError
from core.log import log
from param2.purposes import PURPOSES

RETRY_STATUS = frozenset({408, 425, 429, 500, 502, 503, 504})
ATTEMPTS = 3
QUICK_TEXTS = 4
LOCAL_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})


@lru_cache(maxsize=1)
def _tls() -> ssl.SSLContext:
    """Loading certificates takes a few hundred milliseconds, so it happens once."""
    return httpx.create_ssl_context()


class Param2NotConnected(SurakshaError):
    status = 503
    code = "param2_not_connected"


class Param2Error(SurakshaError):
    status = 502
    code = "param2_error"


@dataclass(frozen=True)
class ModelCall:
    at: str
    purpose: str
    feature: str
    texts: int  # asked for
    sent: int  # actually sent to the model; the rest came from the cache
    ms: int
    backend: str
    ok: bool


class VectorCache:
    """float32 vectors in SQLite, keyed by a hash. The text itself is never written here."""

    def __init__(self, path: Path, *, read_only: bool = False) -> None:
        self._lock = threading.Lock()
        self.read_only = read_only
        if read_only:
            self._db = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True, check_same_thread=False)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            self._db = sqlite3.connect(path, check_same_thread=False)
            self._db.execute("CREATE TABLE IF NOT EXISTS vectors (key TEXT PRIMARY KEY, vec BLOB NOT NULL)")
            self._db.commit()

    def get(self, key: str) -> np.ndarray | None:
        with self._lock:
            row = self._db.execute("SELECT vec FROM vectors WHERE key = ?", (key,)).fetchone()
        return np.frombuffer(row[0], dtype=np.float32) if row else None

    def put(self, items: dict[str, np.ndarray]) -> None:
        with self._lock:
            self._db.executemany(
                "INSERT OR REPLACE INTO vectors VALUES (?, ?)",
                [(k, v.astype(np.float32).tobytes()) for k, v in items.items()],
            )
            self._db.commit()

    def delete(self, keys: Sequence[str]) -> None:
        with self._lock:
            self._db.executemany("DELETE FROM vectors WHERE key = ?", [(k,) for k in keys])
            self._db.commit()

    def close(self) -> None:
        with self._lock:
            self._db.close()


def clean(text: str) -> str:
    return " ".join((text or "").split())


def shorten(vectors: np.ndarray, dimensions: int) -> np.ndarray:
    """Keep the first N numbers and re-normalise, as the model card describes."""
    return _unit(vectors[..., :dimensions])


def _unit(vectors: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(vectors, axis=-1, keepdims=True)
    if not np.all(np.isfinite(norms)) or np.any(norms == 0):
        raise Param2Error("Param 2 sent back something unusable.", detail="non-finite or zero vector")
    return vectors / norms


class Param2Client:
    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        model: str,
        backend: str = "event",
        instruction_mode: str = "field",
        cache: VectorCache | None = None,
        recorded: VectorCache | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
        timeout_s: float = 30.0,
        patience_s: float = 2.5,
        batch: int = 32,
    ) -> None:
        if instruction_mode not in ("field", "prefix", "off"):
            raise ValueError("PARAM2_INSTRUCTION_MODE must be field, prefix or off")
        if base_url:
            parts = urlsplit(base_url)
            if parts.scheme != "https" and parts.hostname not in LOCAL_HOSTS:
                raise ValueError("PARAM2_BASE_URL must be https, so the key is never sent in the clear")
        self._url = f"{base_url.rstrip('/')}/embeddings" if base_url else ""
        self._key = api_key
        self._model = model
        self._mode = instruction_mode
        self._cache = cache
        self._recorded = recorded
        self._transport = transport
        self._timeout = timeout_s
        self._patience = patience_s
        self._http: httpx.AsyncClient | None = None
        self._http_loop: asyncio.AbstractEventLoop | None = None
        self._batch = max(1, batch)
        self.backend = backend
        self.used_keys: set[str] | None = None  # set by the evaluation to note which vectors it used
        self.calls: deque[ModelCall] = deque(maxlen=500)
        self.totals = {"calls": 0, "texts_sent": 0, "texts_cached": 0}

    @property
    def connected(self) -> bool:
        local = bool(self._url) and urlsplit(self._url).hostname in LOCAL_HOSTS
        return bool(self._url and self._model and (self._key or local))

    async def embed(self, texts: Sequence[str], *, purpose: str) -> np.ndarray:
        """Unit-length vectors, one row per text, in order."""
        spec = PURPOSES.get(purpose)
        if spec is None:
            raise ValueError(f"unlisted model call: {purpose!r}. Add it to param2/purposes.py")
        wanted = [clean(t) for t in texts]
        if not wanted or any(not t for t in wanted):
            raise ValueError("embed() needs at least one text, and none may be empty")

        instruction = spec.instruction if self._mode != "off" else None
        keys = [self._cache_key(t, instruction) for t in wanted]
        if self.used_keys is not None:
            self.used_keys.update(keys)
        found: dict[str, np.ndarray] = {}
        for key in dict.fromkeys(keys):
            hit = self._lookup(key)
            if hit is not None:
                found[key] = hit
        missing = {k: t for k, t in zip(keys, wanted, strict=True) if k not in found}

        started = time.perf_counter()
        ok = False
        try:
            if missing:
                fresh = await self._fetch(list(missing.values()), instruction)
                new = dict(zip(missing, fresh, strict=True))
                if self._cache is not None:
                    self._cache.put(new)
                found.update(new)
            ok = True
        finally:
            self._record(purpose, spec.feature, len(wanted), len(missing), started, ok)
        return np.stack([found[k] for k in keys])

    def forget_text(self, text: str) -> None:
        """Remove every stored vector of this text, with and without an instruction."""
        if self._cache is None:
            return
        instructions = {None, *(p.instruction for p in PURPOSES.values())}
        self._cache.delete([self._cache_key(clean(text), i) for i in instructions])

    def export(self, path: Path, keys: set[str]) -> None:
        """Copy chosen vectors into a new file (the recorded set that ships with the repo)."""
        target = VectorCache(path)
        target.put({k: v for k in sorted(keys) if (v := self._lookup(k)) is not None})
        target.close()

    def close_recorded(self) -> None:
        if self._recorded is not None:
            self._recorded.close()
            self._recorded = None

    def recent_calls(self, limit: int = 50) -> list[dict[str, Any]]:
        return [asdict(c) for c in list(self.calls)[-limit:]][::-1]

    # ---- internals ----------------------------------------------------------------------------

    def _cache_key(self, text: str, instruction: str | None) -> str:
        # Not the address: any server of the same open weights should give the same vector. If the
        # address ever changes, compare a few vectors first and clear the cache if they differ.
        return hashlib.sha256(f"param2-embedding\x00{instruction or ''}\x00{text}".encode()).hexdigest()

    def _lookup(self, key: str) -> np.ndarray | None:
        for store in (self._cache, self._recorded):
            hit = store.get(key) if store is not None else None
            if hit is not None:
                return hit
        return None

    def _record(self, purpose: str, feature: str, texts: int, sent: int, started: float, ok: bool) -> None:
        call = ModelCall(
            at=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            purpose=purpose,
            feature=feature,
            texts=texts,
            sent=sent,
            ms=round((time.perf_counter() - started) * 1000),
            backend=self.backend if sent else "cache",
            ok=ok,
        )
        self.calls.append(call)
        self.totals["calls"] += 1 if sent else 0
        self.totals["texts_sent"] += sent
        self.totals["texts_cached"] += texts - sent
        log("param2_call", purpose=purpose, texts=texts, sent=sent, ms=call.ms, backend=call.backend, ok=ok)

    async def _fetch(self, texts: list[str], instruction: str | None) -> np.ndarray:
        if not self.connected:
            raise Param2NotConnected(
                "Param 2 is not connected, so I can't search by meaning right now.",
                detail="set PARAM2_API_KEY, PARAM2_BASE_URL and PARAM2_MODEL in api/.env",
            )
        http = self._connection()
        rows = [
            await self._post(http, texts[start : start + self._batch], instruction) for start in range(0, len(texts), self._batch)
        ]
        width = {r.shape[1] for r in rows}
        if len(width) != 1:
            raise Param2Error("Param 2 sent back something unusable.", detail=f"mixed vector sizes {width}")
        return _unit(np.concatenate(rows))

    def _connection(self) -> httpx.AsyncClient:
        """One connection, kept open: reconnecting for every question doubles her wait."""
        loop = asyncio.get_running_loop()
        if self._http is None or self._http.is_closed or self._http_loop is not loop:
            # Redirects stay off so the key can only ever reach the configured address.
            self._http = httpx.AsyncClient(
                transport=self._transport,
                headers={"authorization": f"Bearer {self._key}"} if self._key else {},
                follow_redirects=False,
                verify=_tls(),
            )
            self._http_loop = loop
        return self._http

    async def aclose(self) -> None:
        if self._http is not None and self._http_loop is asyncio.get_running_loop():
            await self._http.aclose()
        self._http = None

    async def _post(self, http: httpx.AsyncClient, texts: list[str], instruction: str | None) -> np.ndarray:
        body: dict[str, Any] = {"model": self._model, "input": texts}
        if instruction and self._mode == "field":
            body["instruction"] = instruction
        elif instruction and self._mode == "prefix":
            body["input"] = [f"{instruction}: {t}" for t in texts]

        async def send() -> httpx.Response | str:
            try:
                async with asyncio.timeout(self._timeout):
                    return await http.post(self._url, json=body, timeout=self._timeout)
            except (httpx.HTTPError, TimeoutError) as exc:
                return type(exc).__name__

        # Someone is waiting for a short request. The event API usually answers in a second or three but now
        # and then stalls for much longer, so a slow one is asked again and the first answer back is used.
        patience = self._patience if len(texts) <= QUICK_TEXTS else self._timeout
        problem, sent = "", 0
        running: set[asyncio.Task[httpx.Response | str]] = set()
        try:
            while running or sent < ATTEMPTS:
                if sent < ATTEMPTS:
                    if problem:
                        await asyncio.sleep(min(8.0, 0.5 * 2**sent))
                    running.add(asyncio.create_task(send()))
                    sent += 1
                done, running = await asyncio.wait(
                    running, timeout=patience if sent < ATTEMPTS else None, return_when=asyncio.FIRST_COMPLETED
                )
                for answer in (task.result() for task in done):
                    if isinstance(answer, str):
                        problem = answer
                    elif answer.status_code == 200:
                        return self._parse(answer, len(texts))
                    else:
                        problem = f"HTTP {answer.status_code}"
                        if answer.status_code in (401, 403):
                            raise Param2NotConnected("Param 2 did not accept our key.", detail=problem)
                        if answer.status_code not in RETRY_STATUS:
                            raise Param2Error("Param 2 is not answering right now. Please try again.", detail=problem)
        finally:
            for task in running:
                task.cancel()
        raise Param2Error("Param 2 is not answering right now. Please try again.", detail=problem)

    @staticmethod
    def _parse(resp: httpx.Response, expected: int) -> np.ndarray:
        try:
            data = sorted(resp.json()["data"], key=lambda row: row["index"])
            vectors = np.asarray([row["embedding"] for row in data], dtype=np.float32)
        except (ValueError, KeyError, TypeError) as exc:
            raise Param2Error("Param 2 sent back something unusable.", detail=repr(exc)) from exc
        if vectors.ndim != 2 or vectors.shape[0] != expected:
            raise Param2Error("Param 2 sent back something unusable.", detail=f"shape {vectors.shape}, wanted {expected} rows")
        return vectors


_client: Param2Client | None = None


def get_client() -> Param2Client:
    global _client
    if _client is None:
        recorded = config.RECORDED_VECTORS
        _client = Param2Client(
            base_url=config.PARAM2_BASE_URL,
            api_key=config.PARAM2_API_KEY,
            model=config.PARAM2_MODEL,
            backend=config.PARAM2_BACKEND,
            instruction_mode=config.PARAM2_INSTRUCTION_MODE,
            cache=VectorCache(config.VAR_DIR / "vectors.sqlite"),
            recorded=VectorCache(recorded, read_only=True) if recorded.exists() else None,
            timeout_s=config.PARAM2_TIMEOUT_S,
            patience_s=config.PARAM2_PATIENCE_S,
            batch=config.PARAM2_BATCH,
        )
    return _client


def set_client(client: Param2Client | None) -> None:
    """Tests only."""
    global _client
    _client = client
