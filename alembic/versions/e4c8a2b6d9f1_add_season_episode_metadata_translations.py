"""add metadata_translations to season and episode

Revision ID: e4c8a2b6d9f1
Revises: d9e4b7c1a2f6
Create Date: 2026-12-19

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e4c8a2b6d9f1"
down_revision: Union[str, None] = "d9e4b7c1a2f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "season",
        sa.Column("metadata_translations", sa.JSON(), nullable=True),
    )
    op.add_column(
        "episode",
        sa.Column("metadata_translations", sa.JSON(), nullable=True),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("episode", "metadata_translations")
    op.drop_column("season", "metadata_translations")
