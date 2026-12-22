"""add appointment reason

Revision ID: 20261222_1300
Revises: 20261222_1200
Create Date: 2026-12-22 13:00
"""
from alembic import op
import sqlalchemy as sa

revision="20261222_1300"
down_revision="20261222_1200"
branch_labels=None
depends_on=None


def upgrade():
    op.add_column(
        "appointments",
        sa.Column("reason",sa.String(length=500),nullable=False,server_default=""),
    )


def downgrade():
    op.drop_column("appointments","reason")
