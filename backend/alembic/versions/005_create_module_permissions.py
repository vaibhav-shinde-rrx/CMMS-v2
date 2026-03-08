"""Create module_permissions table.

Revision ID: 005_module_permissions
Revises: 004_roles
Create Date: 2026-03-06

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision: str = "005_module_permissions"
down_revision: Union[str, Sequence[str], None] = "004_roles"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "module_permissions",
        sa.Column("module_permission_id", UUID(as_uuid=True), primary_key=True),
        sa.Column("module_name", sa.String(100), nullable=False),
        sa.Column("permission_name", sa.String(50), nullable=False),
        sa.Column("permission_key", sa.String(150), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", UUID(as_uuid=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["created_by"], ["users.user_id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["users.user_id"]),
    )
    op.create_index(
        "uq_permission_key",
        "module_permissions",
        ["permission_key"],
        unique=True,
    )
    op.create_index(
        "uq_module_name_permission_name",
        "module_permissions",
        ["module_name", "permission_name"],
        unique=True,
    )
    op.create_index("idx_module_permissions_module_name", "module_permissions", ["module_name"])
    op.create_index("idx_module_permissions_is_active", "module_permissions", ["is_active"])


def downgrade() -> None:
    op.drop_table("module_permissions")
