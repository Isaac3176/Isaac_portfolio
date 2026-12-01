"""played_hands: one row per visitor decision

Revision ID: 0001
Revises:
Create Date: 2026-11-30
"""

from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "played_hands",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("hand_id", sa.String(16), nullable=False),
        sa.Column("policy_version", sa.String(32), nullable=False),
        sa.Column("action", sa.String(8), nullable=False),
        sa.Column("decision_ms", sa.Integer(), nullable=False),
        sa.Column("fast_click", sa.Boolean(), nullable=False),
        sa.Column("bot_bluff_frequency", sa.Float(), nullable=False),
        sa.Column("hero_shown", sa.String(16), nullable=False),
        sa.Column("outcome", sa.String(16), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("action IN ('call', 'fold')", name="ck_played_hands_action"),
        sa.CheckConstraint("outcome IN ('correct', 'mistake', 'breakeven')", name="ck_played_hands_outcome"),
        sa.CheckConstraint("decision_ms >= 0", name="ck_played_hands_decision_ms"),
    )
    op.create_index("ix_played_hands_hand_id", "played_hands", ["hand_id"])


def downgrade() -> None:
    op.drop_index("ix_played_hands_hand_id", table_name="played_hands")
    op.drop_table("played_hands")
