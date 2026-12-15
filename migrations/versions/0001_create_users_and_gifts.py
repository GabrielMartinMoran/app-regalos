"""create users and gifts tables

Revision ID: 0001
Revises:
Create Date: 2026-12-15

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("username", sa.String(), nullable=False),
        sa.Column("hashed_password", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("groups", sa.JSON(), nullable=False),
        sa.PrimaryKeyConstraint("username"),
    )
    op.create_table(
        "gifts",
        sa.Column("gift_id", sa.String(), nullable=False),
        sa.Column("username", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("detail", sa.Text(), nullable=False),
        sa.Column("claimer", sa.String(), nullable=True),
        sa.ForeignKeyConstraint(["username"], ["users.username"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["claimer"], ["users.username"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("gift_id"),
    )
    op.create_index("ix_gifts_username", "gifts", ["username"])
    op.create_index("ix_gifts_claimer", "gifts", ["claimer"])


def downgrade() -> None:
    op.drop_index("ix_gifts_claimer", table_name="gifts")
    op.drop_index("ix_gifts_username", table_name="gifts")
    op.drop_table("gifts")
    op.drop_table("users")
