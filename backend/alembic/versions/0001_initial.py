from alembic import op
import sqlalchemy as sa


revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Example initial migration creating users and subscriptions tables.

    This script is provided as a reference and is not executed
    automatically.
    """
    op.create_table(
        'users',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('email', sa.String(length=255), nullable=False, unique=True),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('is_active', sa.Boolean, nullable=False, server_default=sa.true()),
        sa.Column('stripe_customer_id', sa.String(length=255)),
    )

    op.create_table(
        'subscriptions',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('user_id', sa.Integer, sa.ForeignKey('users.id'), nullable=False),
        sa.Column('stripe_subscription_id', sa.String(length=255)),
        sa.Column('status', sa.String(length=50), nullable=False, server_default='incomplete'),
        sa.Column('plan_id', sa.String(length=100), nullable=False),
        sa.Column('current_period_end', sa.DateTime(timezone=True)),
    )


def downgrade() -> None:
    op.drop_table('subscriptions')
    op.drop_table('users')
