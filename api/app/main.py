"""Hand History logging API (BUILD.md Cycle 3).

    GET  /health   200 when the database answers, 503 otherwise
    POST /hands    log one visitor decision
"""

from __future__ import annotations

import os
from typing import Annotated, Literal

import sqlalchemy as sa
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from .db import make_engine
from .hands import KnownHand, load_known_hands
from .models import PlayedHand
from .ratelimit import RateLimiter

FAST_CLICK_MS = 2000  # BUILD.md Cycle 3: below this a decision is click-through noise
BLUFF_TOLERANCE = 1e-3  # fixture values are rounded to 4 places
DEFAULT_ORIGINS = "https://isaac3176.github.io,http://localhost:5173,http://localhost:4173"


class HandIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    hand_id: Annotated[str, Field(min_length=1, max_length=16)]
    action: Literal["call", "fold"]
    decision_ms: Annotated[int, Field(ge=0, le=86_400_000)]
    bot_bluff_frequency: Annotated[float, Field(ge=0, le=1)]
    hero_shown: Annotated[list[Annotated[str, Field(min_length=2, max_length=2)]], Field(min_length=2, max_length=2)]


class HandOut(BaseModel):
    id: int
    fast_click: bool
    outcome: str


def client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def create_app(
    engine: sa.Engine | None = None,
    known_hands: dict[str, KnownHand] | None = None,
    limiter: RateLimiter | None = None,
) -> FastAPI:
    app = FastAPI(title="Hand History API", docs_url=None, redoc_url=None, openapi_url=None)
    db = engine if engine is not None else make_engine()
    hands = known_hands if known_hands is not None else load_known_hands()
    limit = limiter if limiter is not None else RateLimiter(limit=20, window_s=60)

    origins = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", DEFAULT_ORIGINS).split(",") if o.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
        max_age=86400,
    )

    @app.get("/health")
    def health() -> JSONResponse:
        try:
            with db.connect() as conn:
                conn.execute(sa.text("SELECT 1"))
        except Exception:
            return JSONResponse({"status": "db_unavailable"}, status_code=503)
        return JSONResponse({"status": "ok"})

    @app.post("/hands", status_code=201)
    def log_hand(body: HandIn, request: Request) -> HandOut:
        if not limit.allow(client_ip(request)):
            raise HTTPException(status_code=429, detail="too many hands, try again in a minute")

        known = hands.get(body.hand_id)
        if known is None:
            raise HTTPException(status_code=422, detail="unknown hand_id")
        if frozenset(body.hero_shown) != known.hero:
            raise HTTPException(status_code=422, detail="hero_shown does not match the hand")
        if abs(body.bot_bluff_frequency - known.bluff_frequency) > BLUFF_TOLERANCE:
            raise HTTPException(status_code=422, detail="bot_bluff_frequency does not match the engine")

        row = PlayedHand(
            hand_id=known.hand_id,
            policy_version=known.policy_version,
            action=body.action,
            decision_ms=body.decision_ms,
            fast_click=body.decision_ms < FAST_CLICK_MS,
            bot_bluff_frequency=known.bluff_frequency,
            hero_shown=" ".join(body.hero_shown),
            outcome=known.outcome(body.action),
        )
        with Session(db) as session, session.begin():
            session.add(row)
            session.flush()
            out = HandOut(id=row.id, fast_click=row.fast_click, outcome=row.outcome)
        return out

    return app
