"""Every test runs against a database built by the Alembic migration, never by create_all.

Locally that is a fresh SQLite file per test. In CI, TEST_DATABASE_URL points
at an empty PostgreSQL service, so the same tests exercise the real migration.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
import sqlalchemy as sa
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from app.db import make_engine
from app.hands import load_known_hands
from app.main import create_app
from app.ratelimit import RateLimiter

API_DIR = Path(__file__).resolve().parent.parent
KNOWN = load_known_hands()


def alembic_config(url: str) -> Config:
    cfg = Config(str(API_DIR / "alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", url)
    return cfg


def normalise(url: str) -> str:
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


@pytest.fixture
def db_url(tmp_path: Path) -> str:
    pg = os.environ.get("TEST_DATABASE_URL")
    if pg:
        url = normalise(pg)
        command.downgrade(alembic_config(url), "base")  # start every test from an empty schema
        return url
    return f"sqlite:///{tmp_path / 'test.db'}"


@pytest.fixture
def engine(db_url: str):
    command.upgrade(alembic_config(db_url), "head")
    eng = make_engine(db_url)
    yield eng
    eng.dispose()


@pytest.fixture
def client(engine: sa.Engine):
    app = create_app(engine=engine, known_hands=KNOWN, limiter=RateLimiter(limit=1000, window_s=60))
    with TestClient(app) as c:
        yield c


@pytest.fixture
def hand() -> dict:
    """A valid request body for the shipped hand, built from the engine's own values."""
    known = KNOWN["0001"]
    return {
        "hand_id": "0001",
        "action": "call",
        "decision_ms": 6400,
        "bot_bluff_frequency": known.bluff_frequency,
        "hero_shown": sorted(known.hero),
    }
