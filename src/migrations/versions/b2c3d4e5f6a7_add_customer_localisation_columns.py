"""add customer localisation columns: customers.country, customers.currency

Supports location-based localisation (currency + language) by recording each
customer's country and preferred billing currency.

Revision ID: b2c3d4e5f6a7
Revises: a1b2c3d4e5f6
Create Date: 2026-06-10 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = 'b2c3d4e5f6a7'
down_revision = 'a1b2c3d4e5f6'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('customers', sa.Column('country', sa.String(), nullable=True))
    op.add_column('customers', sa.Column('currency', sa.String(), nullable=True))


def downgrade():
    op.drop_column('customers', 'currency')
    op.drop_column('customers', 'country')
