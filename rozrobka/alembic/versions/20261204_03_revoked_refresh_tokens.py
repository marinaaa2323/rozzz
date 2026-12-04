"""Add revoked refresh token table

Revision ID: 20261204_03
Revises: 20261204_02
Create Date: 2026-12-04
"""

from alembic import op
import sqlalchemy as sa

revision = "20261204_03"
down_revision = "20261204_02"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "revoked_refresh_tokens",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("jti", sa.String(length=64), nullable=False),
        sa.Column(
            "revoked_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.UniqueConstraint("jti", name="uq_revoked_refresh_tokens_jti"),
    )
    op.create_index(
        "ix_revoked_refresh_tokens_jti",
        "revoked_refresh_tokens",
        ["jti"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("ix_revoked_refresh_tokens_jti", table_name="revoked_refresh_tokens")
    op.drop_table("revoked_refresh_tokens")
