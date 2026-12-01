from __future__ import annotations

import os

import sqlalchemy as sa


def database_url() -> str:
    """DATABASE_URL as SQLAlchemy wants it. Railway hands out `postgresql://`; we use psycopg 3."""
    url = os.environ.get("DATABASE_URL", "")
    if not url:
        raise RuntimeError("DATABASE_URL is not set")
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return "postgresql+psycopg://" + url[len(prefix):]
    return url


def make_engine(url: str | None = None) -> sa.Engine:
    return sa.create_engine(url or database_url(), pool_pre_ping=True)
