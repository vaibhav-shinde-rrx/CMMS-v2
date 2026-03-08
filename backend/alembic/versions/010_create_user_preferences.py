"""Create user_preferences table per LDM.

Revision ID: 010_create_user_preferences
Revises: 009_create_refresh_tokens
Create Date: 2026-03-08

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision: str = "010_create_user_preferences"
down_revision: Union[str, Sequence[str], None] = "009_create_refresh_tokens"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "user_preferences",
        sa.Column("user_id", UUID(as_uuid=True), primary_key=True),
        sa.Column("email_notifications_enabled", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("sms_notifications_enabled", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("timezone", sa.String(100), nullable=False, server_default="UTC"),
        sa.Column("temperature_unit", sa.String(10), nullable=False, server_default="C"),
        sa.Column("vibration_unit", sa.String(20), nullable=False, server_default="mm/s"),
        sa.Column("pressure_unit", sa.String(20), nullable=False, server_default="bar"),
        sa.Column("volume_unit", sa.String(20), nullable=False, server_default="L"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", UUID(as_uuid=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.user_id"]),
        sa.ForeignKeyConstraint(["created_by"], ["users.user_id"]),
        sa.ForeignKeyConstraint(["updated_by"], ["users.user_id"]),
    )


def downgrade() -> None:
    op.drop_table("user_preferences")
