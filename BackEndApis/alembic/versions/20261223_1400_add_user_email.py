"""add email to user accounts

Revision ID: 20261223_1400
Revises: 20261222_1300
Create Date: 2026-12-23 14:00
"""
from alembic import op
import sqlalchemy as sa

revision="20261223_1400"
down_revision="20261222_1300"
branch_labels=None
depends_on=None


def upgrade():
    op.add_column(
        "users",
        sa.Column("email",sa.String(length=254),nullable=True),
    )
    op.create_unique_constraint("uq_users_email","users",["email"])


def downgrade():
    op.drop_constraint("uq_users_email","users",type_="unique")
    op.drop_column("users","email")
