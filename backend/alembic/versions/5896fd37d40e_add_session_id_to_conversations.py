"""add session_id to conversations

Revision ID: 5896fd37d40e
Revises: d89a08e2b431
Create Date: 2026-10-17 12:43:29.555787

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5896fd37d40e'
down_revision: Union[str, Sequence[str], None] = 'd89a08e2b431'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
