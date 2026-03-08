"""Create users table.

Revision ID: 001_users
Revises:
Create Date: 2026-03-06

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision: str = "001_users"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("user_id", UUID(as_uuid=True), primary_key=True),
        sa.Column("okta_user_id", sa.String(150), nullable=True),
        sa.Column("auth_provider", sa.String(50), nullable=False, server_default="LOCAL"),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=True),
        sa.Column("password_salt", sa.String(255), nullable=True),
        sa.Column("first_name", sa.String(100), nullable=False),
        sa.Column("last_name", sa.String(100), nullable=True),
        sa.Column("job_title", sa.String(150), nullable=True),
        sa.Column("phone_number", sa.String(30), nullable=True),
        sa.Column("street_address", sa.String(255), nullable=True),
        sa.Column("city", sa.String(100), nullable=True),
        sa.Column("state", sa.String(100), nullable=True),
        sa.Column("country", sa.String(100), nullable=True),
        sa.Column("postal_code", sa.String(20), nullable=True),
        sa.Column("is_email_verified", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("failed_login_attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_locked", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("lockout_until", sa.DateTime(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("is_system_user", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("last_login_at", sa.DateTime(), nullable=True),
        sa.Column("password_updated_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", UUID(as_uuid=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
    )
    op.create_index("uq_email", "users", ["email"], unique=True)
    op.create_index(
        "uq_okta_user_id",
        "users",
        ["okta_user_id"],
        unique=True,
        postgresql_where=sa.text("okta_user_id IS NOT NULL"),
    )
    op.create_index("idx_users_is_active", "users", ["is_active"])
    op.create_index("idx_users_is_system_user", "users", ["is_system_user"])
    op.create_index("idx_users_last_login_at", "users", ["last_login_at"])
    op.create_foreign_key(
        "fk_users_created_by", "users", "users", ["created_by"], ["user_id"]
    )
    op.create_foreign_key(
        "fk_users_updated_by", "users", "users", ["updated_by"], ["user_id"]
    )


def downgrade() -> None:
    op.drop_table("users")
