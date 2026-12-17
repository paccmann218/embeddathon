"""Runtime config. Every value is an env var, so local, container and tests share one code path.

Param 2 Embedding is the only AI model here. There is no setting for any other model, because there
is no code that could use one (tests/test_no_hidden_models.py keeps it that way).
"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

API_ROOT = Path(__file__).resolve().parent
load_dotenv(API_ROOT / ".env")


def _s(key: str, default: str = "") -> str:
    return (os.getenv(key) or default).strip()


def _i(key: str, default: int) -> int:
    raw = _s(key)
    return int(raw) if raw else default


def _f(key: str, default: float) -> float:
    raw = _s(key)
    return float(raw) if raw else default


def _b(key: str) -> bool:
    return _s(key).lower() in ("1", "true", "yes", "on")


# ---- Param 2 Embedding ------------------------------------------------------------------------
PARAM2_API_KEY = _s("PARAM2_API_KEY")
PARAM2_BASE_URL = _s("PARAM2_BASE_URL").rstrip("/")
PARAM2_MODEL = _s("PARAM2_MODEL", "param2-embedding")
# "event" is the hackathon API, "self" is our own copy of the same open weights. Label only: both
# speak the same protocol, and the label is shown to users on the model-calls page.
PARAM2_BACKEND = _s("PARAM2_BACKEND", "event")
# How the query instruction travels: "field" (the server's `instruction` parameter), "prefix"
# ("<instruction>: <text>", the format on the model card) or "off".
PARAM2_INSTRUCTION_MODE = _s("PARAM2_INSTRUCTION_MODE", "field")
PARAM2_TIMEOUT_S = _f("PARAM2_TIMEOUT_S", 30.0)
PARAM2_PATIENCE_S = _f("PARAM2_PATIENCE_S", 2.5)  # then a short request is asked again
PARAM2_BATCH = _i("PARAM2_BATCH", 32)
VAR_DIR = Path(_s("SURAKSHA_VAR_DIR", str(API_ROOT / "var")))
# Vectors Param 2 produced earlier for the sample story and the test set, shipped with the repo so
# the evaluation can be re-run without a key.
RECORDED_VECTORS = Path(_s("PARAM2_RECORDED_VECTORS", str(API_ROOT / "data" / "recorded_vectors.sqlite")))

# ---- Suraksha ---------------------------------------------------------------------------------
PARENT_ID = _s("SURAKSHA_PARENT_ID", "amma")
PORT = _i("SURAKSHA_PORT", 8002)
TZ = _s("SURAKSHA_TZ", "Asia/Kolkata")
AWS_REGION = _s("AWS_REGION", _s("AWS_DEFAULT_REGION", "us-east-1"))
TABLE_NAME = _s("SURAKSHA_TABLE", "SurakshaYaad")
SECRET_NAME = _s("SURAKSHA_SECRET_NAME")
VAPID_SUBJECT = _s("SURAKSHA_VAPID_SUBJECT", "mailto:suraksha@example.org")
PUBLIC_WEB_URL = _s("PUBLIC_WEB_URL", "http://localhost:3000")
CORS_ORIGINS = [o.strip() for o in _s("CORS_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",") if o.strip()]

MESSAGE_EXPIRY_MIN = _i("MESSAGE_EXPIRY_MIN", 120)
MED_FOLLOWUP_MIN = _i("MED_FOLLOWUP_MIN", 20)
MED_MISSED_MIN = _i("MED_MISSED_MIN", 60)
MEMORY_CONTEXT_LIMIT = _i("MEMORY_CONTEXT_LIMIT", 12)

# ---- public demo limits -----------------------------------------------------------------------
MAX_TEXT_CHARS = _i("MAX_TEXT_CHARS", 500)
MAX_VOICE_NOTE_BYTES = _i("MAX_VOICE_NOTE_BYTES", 1_500_000)
MAX_VISITORS = _i("MAX_VISITORS", 300)
TURNS_PER_MINUTE = _i("TURNS_PER_MINUTE", 30)


def on_lambda() -> bool:
    return bool(os.getenv("AWS_LAMBDA_FUNCTION_NAME"))
