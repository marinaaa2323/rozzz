"""Add booking lookup index

Revision ID: 20261204_02
Revises: 20261204_01
Create Date: 2026-12-04
"""

from alembic import op

revision = "20261204_02"
down_revision = "20261204_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index(
        "ix_bookings_resource_time_status",
        "bookings",
        ["resource_id", "start_time", "status"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_bookings_resource_time_status", table_name="bookings")
