"""add whatsapp engine

Revision ID: 8857ef0373b2
Revises: 678efbc01100
Create Date: 2026-04-29 12:35:37.486190

Creates whatsapp_accounts, whatsapp_templates, whatsapp_messages.
"""
from collections.abc import Sequence
from typing import Union

from alembic import op
import sqlalchemy as sa


revision: str = "8857ef0373b2"
down_revision: Union[str, None] = "678efbc01100"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "whatsapp_accounts",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column(
            "tenant_id",
            sa.String(length=36),
            sa.ForeignKey("tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("phone_number_id", sa.String(length=50), nullable=False),
        sa.Column("display_phone_number", sa.String(length=20), nullable=False),
        sa.Column("business_account_id", sa.String(length=50), nullable=True),
        sa.Column("access_token", sa.String(length=500), nullable=True),
        sa.Column("verify_token", sa.String(length=200), nullable=True),
        sa.Column("provider", sa.String(length=20), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("phone_number_id", name="uq_whatsapp_accounts_phone_number_id"),
    )
    op.create_index("ix_whatsapp_accounts_id", "whatsapp_accounts", ["id"])
    op.create_index("ix_whatsapp_accounts_tenant_id", "whatsapp_accounts", ["tenant_id"])
    op.create_index("ix_whatsapp_accounts_phone_number_id", "whatsapp_accounts", ["phone_number_id"])
    op.create_index("ix_whatsapp_accounts_deleted_at", "whatsapp_accounts", ["deleted_at"])

    op.create_table(
        "whatsapp_templates",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column(
            "tenant_id",
            sa.String(length=36),
            sa.ForeignKey("tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("language", sa.String(length=10), nullable=False),
        sa.Column("category", sa.String(length=20), nullable=False),
        sa.Column("body", sa.String(length=4000), nullable=False),
        sa.Column("variable_count", sa.Integer(), nullable=False),
        sa.Column("is_approved", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint(
            "tenant_id", "name", "language",
            name="uq_whatsapp_templates_tenant_name_lang",
        ),
    )
    op.create_index("ix_whatsapp_templates_id", "whatsapp_templates", ["id"])
    op.create_index("ix_whatsapp_templates_tenant_id", "whatsapp_templates", ["tenant_id"])
    op.create_index("ix_whatsapp_templates_name", "whatsapp_templates", ["name"])
    op.create_index("ix_whatsapp_templates_deleted_at", "whatsapp_templates", ["deleted_at"])

    op.create_table(
        "whatsapp_messages",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column(
            "tenant_id",
            sa.String(length=36),
            sa.ForeignKey("tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "client_id",
            sa.String(length=36),
            sa.ForeignKey("clients.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "account_id",
            sa.String(length=36),
            sa.ForeignKey("whatsapp_accounts.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("direction", sa.String(length=10), nullable=False),
        sa.Column("wa_message_id", sa.String(length=100), nullable=True),
        sa.Column("wa_phone", sa.String(length=25), nullable=False),
        sa.Column("message_type", sa.String(length=20), nullable=False),
        sa.Column("content", sa.String(length=8000), nullable=True),
        sa.Column("template_name", sa.String(length=200), nullable=True),
        sa.Column("template_language", sa.String(length=10), nullable=True),
        sa.Column("template_variables", sa.JSON(), nullable=True),
        sa.Column("media_url", sa.String(length=1000), nullable=True),
        sa.Column("media_mime_type", sa.String(length=100), nullable=True),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("error_message", sa.String(length=1000), nullable=True),
        sa.Column("provider", sa.String(length=20), nullable=False),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("delivered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("raw_payload", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_whatsapp_messages_id", "whatsapp_messages", ["id"])
    op.create_index("ix_whatsapp_messages_tenant_id", "whatsapp_messages", ["tenant_id"])
    op.create_index("ix_whatsapp_messages_client_id", "whatsapp_messages", ["client_id"])
    op.create_index("ix_whatsapp_messages_account_id", "whatsapp_messages", ["account_id"])
    op.create_index("ix_whatsapp_messages_direction", "whatsapp_messages", ["direction"])
    op.create_index("ix_whatsapp_messages_wa_message_id", "whatsapp_messages", ["wa_message_id"])
    op.create_index("ix_whatsapp_messages_wa_phone", "whatsapp_messages", ["wa_phone"])
    op.create_index("ix_whatsapp_messages_status", "whatsapp_messages", ["status"])


def downgrade() -> None:
    op.drop_table("whatsapp_messages")
    op.drop_table("whatsapp_templates")
    op.drop_table("whatsapp_accounts")
