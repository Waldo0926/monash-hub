"""Unit contacts, enrolment rules, notes, statements, costs, and metadata

Revision ID: f4c2a8b1d903
Revises: d7a1e3b5c902
Create Date: 2026-12-14 07:45:00.000000+00:00
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "f4c2a8b1d903"
down_revision: str | None = "d7a1e3b5c902"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("units", sa.Column("contacts", postgresql.JSONB(), nullable=True))
    op.add_column("units", sa.Column("contact_information", sa.Text(), nullable=True))
    op.add_column("units", sa.Column("enrolment_rules", postgresql.JSONB(), nullable=True))
    op.add_column("units", sa.Column("special_notes", sa.Text(), nullable=True))
    op.add_column("units", sa.Column("handbook_statement", sa.Text(), nullable=True))
    op.add_column("units", sa.Column("attendance_requirements", sa.Text(), nullable=True))
    op.add_column("units", sa.Column("fieldwork", sa.Text(), nullable=True))
    op.add_column("units", sa.Column("other_unit_costs", sa.Text(), nullable=True))
    op.add_column("units", sa.Column("study_level", sa.String(length=64), nullable=True))
    op.add_column("units", sa.Column("eftsl", sa.String(length=32), nullable=True))
    op.add_column("units", sa.Column("quota_info", sa.Text(), nullable=True))
    op.add_column("unit_assessments", sa.Column("hurdle_detail", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("unit_assessments", "hurdle_detail")
    op.drop_column("units", "quota_info")
    op.drop_column("units", "eftsl")
    op.drop_column("units", "study_level")
    op.drop_column("units", "other_unit_costs")
    op.drop_column("units", "fieldwork")
    op.drop_column("units", "attendance_requirements")
    op.drop_column("units", "handbook_statement")
    op.drop_column("units", "special_notes")
    op.drop_column("units", "enrolment_rules")
    op.drop_column("units", "contact_information")
    op.drop_column("units", "contacts")
