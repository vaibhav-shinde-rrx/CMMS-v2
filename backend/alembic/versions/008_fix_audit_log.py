"""Fix audit_log: rename PK to audit_id, add indexes per LDM.

Revision ID: 008_fix_audit_log
Revises: 007_audit_log
Create Date: 2026-03-08

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "008_fix_audit_log"
down_revision: Union[str, Sequence[str], None] = "007_audit_log"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Rename primary key column audit_log_id -> audit_id
    op.alter_column(
        "audit_log",
        "audit_log_id",
        new_column_name="audit_id",
    )
    # 2. Add three standalone indexes per LDM
    op.create_index(
        "idx_audit_log_entity_id",
        "audit_log",
        ["entity_id"],
    )
    op.create_index(
        "idx_audit_log_action_type",
        "audit_log",
        ["action_type"],
    )
    op.create_index(
        "idx_audit_log_tenant_id",
        "audit_log",
        ["tenant_id"],
    )


def downgrade() -> None:
    op.drop_index("idx_audit_log_tenant_id", table_name="audit_log")
    op.drop_index("idx_audit_log_action_type", table_name="audit_log")
    op.drop_index("idx_audit_log_entity_id", table_name="audit_log")
    op.alter_column(
        "audit_log",
        "audit_id",
        new_column_name="audit_log_id",
    )
