from __future__ import annotations

from datetime import datetime

import sqlalchemy as sa
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class PlayedHand(Base):
    """One visitor decision. No IP, no user agent, no identifiers (BUILD.md §0 rule 3)."""

    __tablename__ = "played_hands"
    __table_args__ = (
        sa.CheckConstraint("action IN ('call', 'fold')", name="ck_played_hands_action"),
        sa.CheckConstraint("outcome IN ('correct', 'mistake', 'breakeven')", name="ck_played_hands_outcome"),
        sa.CheckConstraint("decision_ms >= 0", name="ck_played_hands_decision_ms"),
    )

    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True)
    hand_id: Mapped[str] = mapped_column(sa.String(16), nullable=False, index=True)
    policy_version: Mapped[str] = mapped_column(sa.String(32), nullable=False)
    action: Mapped[str] = mapped_column(sa.String(8), nullable=False)
    decision_ms: Mapped[int] = mapped_column(sa.Integer, nullable=False)
    # Decisions under 2 s are click-through noise: kept, but flagged (BUILD.md Cycle 3).
    fast_click: Mapped[bool] = mapped_column(sa.Boolean, nullable=False)
    bot_bluff_frequency: Mapped[float] = mapped_column(sa.Float, nullable=False)
    hero_shown: Mapped[str] = mapped_column(sa.String(16), nullable=False)
    outcome: Mapped[str] = mapped_column(sa.String(16), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
    )
