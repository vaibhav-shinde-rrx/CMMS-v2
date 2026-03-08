"""Create audit_log table.

Revision ID: 007_audit_log
Revises: 006_mapping_tables
Create Date: 2026-03-06

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB, UUID

revision: str = "007_audit_log"
down_revision: Union[str, Sequence[str], None] = "006_mapping_tables"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "audit_log",
        sa.Column("audit_log_id", UUID(as_uuid=True), primary_key=True),
        sa.Column("action_type", sa.String(50), nullable=False),
        sa.Column("entity_name", sa.String(100), nullable=False),
        sa.Column("entity_id", UUID(as_uuid=True), nullable=False),
        sa.Column("old_value", JSONB(), nullable=True),
        sa.Column("new_value", JSONB(), nullable=True),
        sa.Column("changed_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("changed_by", UUID(as_uuid=True), nullable=False),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["changed_by"], ["users.user_id"]),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.tenant_id"]),
    )
    op.create_index(
        "idx_audit_log_entity_name_entity_id",
        "audit_log",
        ["entity_name", "entity_id"],
    )
    op.create_index("idx_audit_log_entity_name", "audit_log", ["entity_name"])
    op.create_index("idx_audit_log_changed_at", "audit_log", ["changed_at"])
    op.create_index("idx_audit_log_changed_by", "audit_log", ["changed_by"])


def downgrade() -> None:
    op.drop_table("audit_log")
