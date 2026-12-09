"""Add difficulty levels to challenges.

Revision ID: c1e49a7283bd
Revises: a3e1c5d7b9f2, f73a96c97449
Create Date: 2026-12-09
"""

import sqlalchemy as sa
from alembic import op

from CTFd.utils.migrations.challenge_difficulty import backfill_challenge_difficulty

revision = "c1e49a7283bd"
down_revision = ("a3e1c5d7b9f2", "f73a96c97449")
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "challenges",
        sa.Column(
            "difficulty",
            sa.String(length=16),
            nullable=False,
            server_default="medium",
        ),
    )
    backfill_challenge_difficulty(op.get_bind())


def downgrade():
    op.drop_column("challenges", "difficulty")
