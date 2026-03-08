"""Create tenants table. Case-insensitive unique on tenant_name and tenant_code.

Revision ID: 002_tenants
Revises: 001_users
Create Date: 2026-03-06

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision: str = "002_tenants"
down_revision: Union[str, Sequence[str], None] = "001_users"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "tenants",
        sa.Column("tenant_id", UUID(as_uuid=True), primary_key=True),
        sa.Column("tenant_name", sa.String(150), nullable=False),
        sa.Column("tenant_code", sa.String(50), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("subscription_plan", sa.String(50), nullable=True, server_default="Basic"),
        sa.Column("timezone", sa.String(100), nullable=True, server_default="UTC"),
        sa.Column("primary_contact_name", sa.String(150), nullable=False),
        sa.Column("primary_contact_email", sa.String(150), nullable=False),
        sa.Column("primary_contact_phone", sa.String(30), nullable=False),
        sa.Column("secondary_contact_name", sa.String(150), nullable=True),
        sa.Column("secondary_contact_email", sa.String(150), nullable=True),
        sa.Column("secondary_contact_phone", sa.String(30), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", UUID(as_uuid=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["created_by"], ["users.user_id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["users.user_id"]),
    )
    op.execute(
        "CREATE UNIQUE INDEX uq_tenant_name_lower ON tenants (LOWER(tenant_name));"
    )
    op.execute(
        "CREATE UNIQUE INDEX uq_tenant_code_lower ON tenants (LOWER(tenant_code));"
    )
    op.create_index("idx_tenants_is_active", "tenants", ["is_active"])


def downgrade() -> None:
    op.drop_table("tenants")
