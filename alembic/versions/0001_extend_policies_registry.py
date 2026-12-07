"""Extend policies table for Phase 6 Policy Registry & Intelligence

Revision ID: 0001_extend_policies
Revises:
Create Date: 2026-12-01
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "0001_extend_policies"
down_revision = None
branch_labels = None
depends_on = None

NEW_COLUMNS = [
    ("policy_code", sa.String(64), True),
    ("government_department", sa.String(255), True),
    ("objectives", sa.Text(), True),
    ("intervention_type", sa.String(120), True),
    ("approved_budget_crore", sa.Float(), True),
    ("allocated_budget_crore", sa.Float(), True),
    ("released_funds_crore", sa.Float(), True),
    ("actual_expenditure_crore", sa.Float(), True),
    ("budget_currency", sa.String(16), True),
    ("budget_financial_year", sa.String(32), True),
    ("budget_source", sa.String(255), True),
    ("funding_source", sa.String(255), True),
    ("announcement_date", sa.String(32), True),
    ("approval_date", sa.String(32), True),
    ("implementation_date", sa.String(32), True),
    ("completion_date", sa.String(32), True),
    ("duration_years", sa.Integer(), True),
    ("lifecycle_status", sa.String(40), False),
    ("geographic_coverage", sa.String(100), True),
    ("district_coverage", sa.JSON(), True),
    ("river_basin", sa.String(255), True),
    ("source_url", sa.Text(), True),
    ("supporting_document", sa.Text(), True),
    ("evidence_category", sa.String(100), True),
    ("verification_status", sa.String(50), False),
    ("last_verified_date", sa.String(32), True),
    ("data_provenance", sa.String(255), True),
    ("research_notes", sa.Text(), True),
    ("is_preventive", sa.Boolean(), False),
]


def upgrade() -> None:
    bind = op.get_bind()
    insp = inspect(bind)
    if "policies" not in insp.get_table_names():
        return
    existing = {c["name"] for c in insp.get_columns("policies")}
    for name, col_type, nullable in NEW_COLUMNS:
        if name not in existing:
            server_default = None
            if not nullable:
                if name == "lifecycle_status":
                    server_default = sa.text("'Unknown / Unverified'")
                elif name == "verification_status":
                    server_default = sa.text("'Unverified'")
                elif name == "is_preventive":
                    server_default = sa.true()
            op.add_column("policies", sa.Column(name, col_type, nullable=nullable, server_default=server_default))


def downgrade() -> None:
    bind = op.get_bind()
    insp = inspect(bind)
    if "policies" not in insp.get_table_names():
        return
    existing = {c["name"] for c in insp.get_columns("policies")}
    for name, _, _ in reversed(NEW_COLUMNS):
        if name in existing:
            op.drop_column("policies", name)
