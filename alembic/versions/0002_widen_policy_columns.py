"""Widen policy text columns for PostgreSQL compatibility

Revision ID: 0002_widen_policy_cols
Revises: 0001_extend_policies
Create Date: 2026-12-01
"""

from alembic import op
import sqlalchemy as sa

revision = "0002_widen_policy_cols"
down_revision = "0001_extend_policies"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "sqlite":
        return
    op.alter_column("policies", "policy_type", type_=sa.String(255), existing_nullable=False)
    op.alter_column("policies", "intervention_type", type_=sa.String(255), existing_nullable=True)
    op.alter_column("policies", "geographic_coverage", type_=sa.Text(), existing_nullable=True)


def downgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "sqlite":
        return
    op.alter_column("policies", "geographic_coverage", type_=sa.String(100), existing_nullable=True)
    op.alter_column("policies", "intervention_type", type_=sa.String(120), existing_nullable=True)
    op.alter_column("policies", "policy_type", type_=sa.String(100), existing_nullable=False)
