"""One address for everything: the API under /api and the built website at /."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import app as api
from app import lifespan

SITE = Path(__file__).resolve().parent.parent / "web" / "out"

server = FastAPI(title="Suraksha Yaad", lifespan=lifespan, openapi_url=None)
server.mount("/api", api)
if SITE.exists():
    server.mount("/", StaticFiles(directory=SITE, html=True))
