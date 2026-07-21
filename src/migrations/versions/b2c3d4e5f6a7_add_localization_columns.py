"""add localisation columns: customers.country/locale/currency, invoices.currency/locale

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
    op.add_column('customers', sa.Column('country', sa.String(), nullable=True, server_default='US'))
    op.add_column('customers', sa.Column('locale', sa.String(), nullable=True, server_default='en-US'))
    op.add_column('customers', sa.Column('currency', sa.String(), nullable=True, server_default='USD'))
    op.add_column('invoices', sa.Column('currency', sa.String(), nullable=True, server_default='USD'))
    op.add_column('invoices', sa.Column('locale', sa.String(), nullable=True, server_default='en-US'))


def downgrade():
    op.drop_column('invoices', 'locale')
    op.drop_column('invoices', 'currency')
    op.drop_column('customers', 'currency')
    op.drop_column('customers', 'locale')
    op.drop_column('customers', 'country')
