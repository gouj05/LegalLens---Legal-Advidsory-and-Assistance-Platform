"""fix missing conversation session_id

Revision ID: 880c21838690
Revises: 5896fd37d40e
Create Date: 2026-10-17 12:46:27.845600

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '880c21838690'
down_revision: Union[str, Sequence[str], None] = '5896fd37d40e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "conversations",
        sa.Column("session_id", sa.String(length=64), nullable=True)
    )
    op.create_index(
        "ix_conversations_session_id",
        "conversations",
        ["session_id"],
        unique=False
    )


def downgrade() -> None:
    op.drop_index(
        "ix_conversations_session_id",
        table_name="conversations"
    )
    op.drop_column("conversations", "session_id")