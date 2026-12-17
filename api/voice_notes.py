"""Recorded voices of real people: family answers, played back exactly as spoken.

The audio is stored and played. It is never transcribed, analysed or imitated.
"""

from __future__ import annotations

import base64
import binascii
import shutil
from pathlib import Path

from config import MAX_VOICE_NOTE_BYTES, VAR_DIR
from core.errors import NotFound
from core.ids import new_id, safe_entity_id

TYPES = {"audio/webm": "webm", "audio/mp4": "m4a", "audio/ogg": "ogg", "audio/mpeg": "mp3"}


def _folder(parent_id: str) -> Path:
    return VAR_DIR / "voice" / safe_entity_id(parent_id)


def save(parent_id: str, audio_base64: str, mime_type: str) -> str:
    kind = TYPES.get(mime_type.split(";")[0].strip().lower())
    if not kind:
        raise ValueError("that kind of recording isn't supported")
    if len(audio_base64) > MAX_VOICE_NOTE_BYTES * 4 // 3 + 4:
        raise ValueError("that recording is too long")
    try:
        audio = base64.b64decode(audio_base64, validate=True)
    except binascii.Error as exc:
        raise ValueError("that recording could not be read") from exc
    if not audio:
        raise ValueError("that recording is empty")
    note_id = new_id()
    folder = _folder(parent_id)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{note_id}.{kind}").write_bytes(audio)
    return note_id


def load(parent_id: str, note_id: str) -> tuple[Path, str]:
    for mime, kind in TYPES.items():
        path = _folder(parent_id) / f"{safe_entity_id(note_id)}.{kind}"
        if path.exists():
            return path, mime
    raise NotFound("That recording is gone.")


def delete(parent_id: str, note_id: str | None) -> None:
    if note_id:
        for kind in TYPES.values():
            (_folder(parent_id) / f"{safe_entity_id(note_id)}.{kind}").unlink(missing_ok=True)


def delete_all(parent_id: str) -> None:
    shutil.rmtree(_folder(parent_id), ignore_errors=True)
