"""create expense tables

Revision ID: 202606260000
Revises: 
Create Date: 2026-06-26 12:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '202606260000'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Create categories table
    op.create_table(
        'categories',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_categories_name'), 'categories', ['name'], unique=True)
    op.create_index(op.f('ix_categories_id'), 'categories', ['id'], unique=False)

    # 2. Create transactions partitioned parent table
    op.execute("""
    CREATE TABLE transactions (
        id UUID NOT NULL,
        user_id UUID NOT NULL,
        amount NUMERIC(12, 4) NOT NULL,
        currency VARCHAR NOT NULL,
        category_id UUID NOT NULL,
        merchant_name VARCHAR NOT NULL,
        notes VARCHAR,
        idempotency_key VARCHAR,
        created_at TIMESTAMP WITH TIME ZONE NOT NULL,
        updated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
        PRIMARY KEY (id, created_at)
    ) PARTITION BY RANGE (created_at);
    """)

    # 3. Create indexes on the partitioned table
    op.execute("CREATE INDEX ix_transactions_user_id ON transactions (user_id);")
    op.execute("CREATE INDEX ix_transactions_category_id ON transactions (category_id);")
    op.execute("CREATE INDEX ix_transactions_idempotency_key ON transactions (idempotency_key);")

    # 4. Create initial partition tables
    op.execute("CREATE TABLE transactions_y2026m06 PARTITION OF transactions FOR VALUES FROM ('2026-06-01 00:00:00+00') TO ('2026-07-01 00:00:00+00');")
    op.execute("CREATE TABLE transactions_y2026m07 PARTITION OF transactions FOR VALUES FROM ('2026-07-01 00:00:00+00') TO ('2026-08-01 00:00:00+00');")
    op.execute("CREATE TABLE transactions_y2026m08 PARTITION OF transactions FOR VALUES FROM ('2026-08-01 00:00:00+00') TO ('2026-09-01 00:00:00+00');")
    op.execute("CREATE TABLE transactions_default PARTITION OF transactions DEFAULT;")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS transactions;")
    op.drop_index(op.f('ix_categories_id'), table_name='categories')
    op.drop_index(op.f('ix_categories_name'), table_name='categories')
    op.drop_table('categories')
