from __future__ import annotations

import sqlalchemy as sa
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from fastapi.testclient import TestClient

from app.main import create_app
from app.models import Base
from app.ratelimit import RateLimiter
from conftest import KNOWN

PAGES_ORIGIN = "https://isaac3176.github.io"


def rows(engine: sa.Engine) -> list[dict]:
    with engine.connect() as conn:
        return [dict(r._mapping) for r in conn.execute(sa.text("SELECT * FROM played_hands ORDER BY id"))]


# --- migration -------------------------------------------------------------


def test_migration_on_empty_db_matches_the_model(engine):
    with engine.connect() as conn:
        diff = compare_metadata(MigrationContext.configure(conn), Base.metadata)
    assert diff == []


def test_schema_holds_no_identifying_columns(engine):
    cols = {c["name"] for c in sa.inspect(engine).get_columns("played_hands")}
    assert cols == {
        "id", "hand_id", "policy_version", "action", "decision_ms", "fast_click",
        "bot_bluff_frequency", "hero_shown", "outcome", "created_at",
    }


# --- health ----------------------------------------------------------------


def test_health_ok(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_health_reports_a_dead_database():
    dead = sa.create_engine("postgresql+psycopg://nobody@127.0.0.1:1/none", connect_args={"connect_timeout": 1})
    with TestClient(create_app(engine=dead, known_hands=KNOWN)) as c:
        r = c.get("/health")
    assert r.status_code == 503


# --- POST /hands -----------------------------------------------------------


def test_playing_a_hand_inserts_exactly_one_row(client, engine, hand):
    r = client.post("/hands", json=hand)
    assert r.status_code == 201, r.text
    [row] = rows(engine)
    assert row["hand_id"] == "0001"
    assert row["policy_version"] == "river_v1"
    assert row["action"] == "call"
    assert row["decision_ms"] == 6400
    assert not row["fast_click"]
    assert row["bot_bluff_frequency"] == KNOWN["0001"].bluff_frequency
    assert row["hero_shown"] == " ".join(sorted(KNOWN["0001"].hero))
    assert row["created_at"] is not None
    assert r.json() == {"id": row["id"], "fast_click": False, "outcome": row["outcome"]}


def test_outcome_is_scored_by_the_engine_not_the_client(client, engine, hand):
    calling_wins = KNOWN["0001"].ev_call > 0
    client.post("/hands", json={**hand, "action": "call"})
    client.post("/hands", json={**hand, "action": "fold"})
    call, fold = rows(engine)
    assert call["outcome"] == ("correct" if calling_wins else "mistake")
    assert fold["outcome"] == ("mistake" if calling_wins else "correct")


def test_fast_clicks_are_kept_and_flagged(client, engine, hand):
    assert client.post("/hands", json={**hand, "decision_ms": 1999}).json()["fast_click"] is True
    assert client.post("/hands", json={**hand, "decision_ms": 2000}).json()["fast_click"] is False
    assert [r["fast_click"] for r in rows(engine)] == [True, False]


def test_hero_cards_in_any_order(client, hand):
    assert client.post("/hands", json={**hand, "hero_shown": hand["hero_shown"][::-1]}).status_code == 201


def test_rejects_requests_that_do_not_match_the_engine(client, engine, hand):
    bad = [
        {**hand, "hand_id": "9999"},
        {**hand, "hero_shown": ["As", "Ah"]},
        {**hand, "bot_bluff_frequency": 0.9},
        {**hand, "action": "raise"},
        {**hand, "decision_ms": -1},
        {**hand, "ip": "1.2.3.4"},
        {k: v for k, v in hand.items() if k != "decision_ms"},
    ]
    for body in bad:
        assert client.post("/hands", json=body).status_code == 422, body
    assert rows(engine) == []


def test_rate_limit(engine, hand):
    app = create_app(engine=engine, known_hands=KNOWN, limiter=RateLimiter(limit=3, window_s=60))
    with TestClient(app) as c:
        codes = [c.post("/hands", json=hand, headers={"x-forwarded-for": "203.0.113.7"}).status_code for _ in range(4)]
        other = c.post("/hands", json=hand, headers={"x-forwarded-for": "203.0.113.8"}).status_code
    assert codes == [201, 201, 201, 429]
    assert other == 201
    assert len(rows(engine)) == 4


def test_cors_allows_the_site(client):
    r = client.options(
        "/hands",
        headers={
            "Origin": PAGES_ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert r.status_code == 200
    assert r.headers["access-control-allow-origin"] == PAGES_ORIGIN


def test_cors_refuses_other_origins(client):
    r = client.options(
        "/hands",
        headers={"Origin": "https://example.com", "Access-Control-Request-Method": "POST"},
    )
    assert "access-control-allow-origin" not in r.headers
