"""add country column to departments, customers, vendors for localisation

Revision ID: b7c8d9e0f1a2
Revises: a1b2c3d4e5f6
Create Date: 2026-07-24 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = 'b7c8d9e0f1a2'
down_revision = 'a1b2c3d4e5f6'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('departments', sa.Column('country', sa.String(), nullable=True, server_default='US'))
    op.add_column('customers', sa.Column('country', sa.String(), nullable=True, server_default='US'))
    op.add_column('vendors', sa.Column('country', sa.String(), nullable=True, server_default='US'))


def downgrade():
    op.drop_column('vendors', 'country')
    op.drop_column('customers', 'country')
    op.drop_column('departments', 'country')
