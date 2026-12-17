"""A hidden model call means disqualification, so the repo checks itself.

Covers the code that ships (api, web, watch): no other AI library, service or browser speech
feature, one file that talks to Param 2, and no test stand-in outside tests.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHIPPED = [ROOT / "api", ROOT / "web" / "src", ROOT / "web" / "public", ROOT / "wear-os"]
SKIP = {".venv", "tests", "node_modules", ".next", "build", ".gradle", "var", "__pycache__"}
SUFFIXES = {".py", ".ts", ".tsx", ".js", ".mjs", ".kt", ".kts", ".json", ".toml", ".txt", ".xml"}

BANNED = re.compile(
    r"openai|anthropic|bedrock|gemini|generativeai|cohere|mistral|ollama|langchain|llama_?index|strands"
    r"|sarvam|elevenlabs|deepgram|whisper|polly|textract|comprehend|amazon.transcribe|rekognition|bhashini"
    r"|sentence.transformers|tensorflow|onnxruntime|huggingface.co/inference|api-inference|/v1/chat|/v1/rerank|/v1/score"
    r"|speechRecognition|speechSynthesis|SpeechRecognizer|TextToSpeech|ML ?Kit",
    re.IGNORECASE,
)
# The server that runs our own copy of Param 2 is the only place model code may load.
OWN_COPY = ROOT / "api" / "param2" / "serve.py"


def shipped_files():
    for base in SHIPPED:
        for path in base.rglob("*"):
            if path.is_file() and path.suffix in SUFFIXES and not SKIP & set(path.relative_to(ROOT).parts):
                yield path


def test_no_other_ai_anywhere_in_the_product():
    found = [
        f"{path.relative_to(ROOT)}:{number}: {line.strip()[:100]}"
        for path in shipped_files()
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1)
        if BANNED.search(line)
    ]
    assert not found, "\n".join(found)


def test_only_the_gateway_calls_the_model():
    callers = [
        str(p.relative_to(ROOT))
        for p in shipped_files()
        if p.suffix == ".py" and re.search(r"/embeddings[\"']|AutoModel|import torch", p.read_text(encoding="utf-8"))
    ]
    assert set(callers) <= {str(Path("api/param2/client.py")), str(OWN_COPY.relative_to(ROOT))}


def test_the_stand_in_never_ships():
    assert not [p for p in shipped_files() if "fake_param2" in p.read_text(encoding="utf-8", errors="ignore").lower()]


def test_no_key_is_committed():
    key = re.compile(r"sk-[A-Za-z0-9_-]{16,}")
    for path in ROOT.rglob("*"):
        parts = set(path.relative_to(ROOT).parts)
        if path.is_file() and path.name != ".env" and not parts & {".venv", "node_modules", ".git", ".next", "var"}:
            if path.suffix in SUFFIXES | {".md", ".yml", ".yaml", ".example", ".sh", ".ps1"}:
                assert not key.search(path.read_text(encoding="utf-8", errors="ignore")), path
