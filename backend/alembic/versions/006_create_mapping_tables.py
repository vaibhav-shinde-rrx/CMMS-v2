"""Create tenant_users, user_group_users, group_roles, role_module_permissions.

Revision ID: 006_mapping_tables
Revises: 005_module_permissions
Create Date: 2026-03-06

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision: str = "006_mapping_tables"
down_revision: Union[str, Sequence[str], None] = "005_module_permissions"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tenant_users",
        sa.Column("tenant_user_id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", UUID(as_uuid=True), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", UUID(as_uuid=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.tenant_id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.user_id"]),
        sa.ForeignKeyConstraint(["created_by"], ["users.user_id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["users.user_id"]),
    )
    op.create_index(
        "uq_tenant_id_user_id",
        "tenant_users",
        ["tenant_id", "user_id"],
        unique=True,
    )
    op.create_index("idx_tenant_users_tenant_id", "tenant_users", ["tenant_id"])
    op.create_index("idx_tenant_users_user_id", "tenant_users", ["user_id"])
    op.create_index("idx_tenant_users_is_active", "tenant_users", ["is_active"])

    op.create_table(
        "user_group_users",
        sa.Column("user_group_user_id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_group_id", UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", UUID(as_uuid=True), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", UUID(as_uuid=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["user_group_id"], ["user_groups.user_group_id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.user_id"]),
        sa.ForeignKeyConstraint(["created_by"], ["users.user_id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["users.user_id"]),
    )
    op.create_index(
        "uq_user_group_id_user_id",
        "user_group_users",
        ["user_group_id", "user_id"],
        unique=True,
    )
    op.create_index("idx_user_group_users_user_group_id", "user_group_users", ["user_group_id"])
    op.create_index("idx_user_group_users_user_id", "user_group_users", ["user_id"])
    op.create_index("idx_user_group_users_is_active", "user_group_users", ["is_active"])

    op.create_table(
        "group_roles",
        sa.Column("group_role_id", UUID(as_uuid=True), primary_key=True),
        sa.Column("user_group_id", UUID(as_uuid=True), nullable=False),
        sa.Column("role_id", UUID(as_uuid=True), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", UUID(as_uuid=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["user_group_id"], ["user_groups.user_group_id"]),
        sa.ForeignKeyConstraint(["role_id"], ["roles.role_id"]),
        sa.ForeignKeyConstraint(["created_by"], ["users.user_id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["users.user_id"]),
    )
    op.create_index(
        "uq_user_group_id_role_id",
        "group_roles",
        ["user_group_id", "role_id"],
        unique=True,
    )
    op.create_index("idx_group_roles_user_group_id", "group_roles", ["user_group_id"])
    op.create_index("idx_group_roles_role_id", "group_roles", ["role_id"])
    op.create_index("idx_group_roles_is_active", "group_roles", ["is_active"])

    op.create_table(
        "role_module_permissions",
        sa.Column("role_module_permission_id", UUID(as_uuid=True), primary_key=True),
        sa.Column("role_id", UUID(as_uuid=True), nullable=False),
        sa.Column("module_permission_id", UUID(as_uuid=True), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", UUID(as_uuid=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["role_id"], ["roles.role_id"]),
        sa.ForeignKeyConstraint(
            ["module_permission_id"], ["module_permissions.module_permission_id"]
        ),
        sa.ForeignKeyConstraint(["created_by"], ["users.user_id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["users.user_id"]),
    )
    op.create_index(
        "uq_role_id_module_permission_id",
        "role_module_permissions",
        ["role_id", "module_permission_id"],
        unique=True,
    )
    op.create_index(
        "idx_role_module_permissions_role_id",
        "role_module_permissions",
        ["role_id"],
    )
    op.create_index(
        "idx_role_module_permissions_module_permission_id",
        "role_module_permissions",
        ["module_permission_id"],
    )
    op.create_index(
        "idx_role_module_permissions_is_active",
        "role_module_permissions",
        ["is_active"],
    )


def downgrade() -> None:
    op.drop_table("role_module_permissions")
    op.drop_table("group_roles")
    op.drop_table("user_group_users")
    op.drop_table("tenant_users")
