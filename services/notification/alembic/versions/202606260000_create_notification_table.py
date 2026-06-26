"""create notification table

Revision ID: 202606260000
Revises:
Create Date: 2026-06-26 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

revision = "202606260000"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        "notification",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.Column("type", sa.String(length=50), nullable=False),
        sa.Column("payload", sa.JSON, nullable=True),
    )

def downgrade() -> None:
    op.drop_table("notification")
