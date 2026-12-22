"""initial secure schema

Revision ID: 20261222_1200
Revises:
Create Date: 2026-12-22 12:00
"""
from alembic import op
import sqlalchemy as sa

revision="20261222_1200"
down_revision=None
branch_labels=None
depends_on=None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id",sa.Integer(),primary_key=True,nullable=False),
        sa.Column("Name",sa.String(length=50),nullable=False),
        sa.Column("UserName",sa.String(length=60),nullable=False),
        sa.Column("password_hash",sa.String(length=200),nullable=False),
        sa.Column("role",sa.Enum("patient","doctor","admin"),nullable=False),
        sa.UniqueConstraint("UserName",name="uq_users_username"),
    )
    op.create_table(
        "areas",
        sa.Column("id",sa.Integer(),primary_key=True),
        sa.Column("areaname",sa.String(length=60),nullable=False),
        sa.UniqueConstraint("areaname",name="uq_areas_name"),
    )
    op.create_table(
        "doctors",
        sa.Column("id",sa.Integer(),primary_key=True),
        sa.Column("user_id",sa.Integer(),nullable=False),
        sa.Column("name",sa.String(length=60),nullable=False),
        sa.Column("specialty",sa.String(length=60),nullable=False),
        sa.Column("is_active",sa.Boolean(),nullable=False,server_default=sa.true()),
        sa.Column("location",sa.String(length=60),nullable=False),
        sa.ForeignKeyConstraint(["user_id"],["users.id"],ondelete="CASCADE"),
        sa.UniqueConstraint("user_id",name="uq_doctors_user"),
    )
    op.create_table(
        "working_hours",
        sa.Column("id",sa.Integer(),primary_key=True,autoincrement=True),
        sa.Column("doctor_id",sa.Integer(),nullable=False),
        sa.Column("area_id",sa.Integer()),
        sa.Column("work_date",sa.Date(),nullable=False),
        sa.Column("start_time",sa.Time(),nullable=False),
        sa.Column("end_time",sa.Time(),nullable=False),
        sa.ForeignKeyConstraint(["doctor_id"],["doctors.id"],ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["area_id"],["areas.id"],ondelete="SET NULL"),
    )
    op.create_table(
        "patients",
        sa.Column("id",sa.Integer(),primary_key=True,autoincrement=True),
        sa.Column("user_id",sa.Integer(),nullable=False),
        sa.Column("name",sa.String(length=60),nullable=False),
        sa.ForeignKeyConstraint(["user_id"],["users.id"],ondelete="CASCADE"),
        sa.UniqueConstraint("user_id",name="uq_patients_user"),
    )
    op.create_table(
        "doctor_areas",
        sa.Column("doctor_id",sa.Integer(),primary_key=True),
        sa.Column("area_id",sa.Integer(),primary_key=True),
        sa.ForeignKeyConstraint(["doctor_id"],["doctors.id"],ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["area_id"],["areas.id"],ondelete="CASCADE"),
    )
    op.create_table(
        "appointments",
        sa.Column("id",sa.Integer(),primary_key=True,autoincrement=True),
        sa.Column("patient_id",sa.Integer(),nullable=False),
        sa.Column("doctor_id",sa.Integer(),nullable=False),
        sa.Column("starts_at",sa.DateTime(),nullable=False),
        sa.Column("reason",sa.String(length=500),nullable=False,server_default=""),
        sa.ForeignKeyConstraint(["patient_id"],["patients.id"],ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["doctor_id"],["doctors.id"],ondelete="RESTRICT"),
        sa.UniqueConstraint("doctor_id","starts_at",name="uq_doctor_appointment_slot"),
    )


def downgrade():
    op.drop_table("appointments")
    op.drop_table("doctor_areas")
    op.drop_table("patients")
    op.drop_table("working_hours")
    op.drop_table("doctors")
    op.drop_table("areas")
    op.drop_table("users")
