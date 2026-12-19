"""add metadata_translations to movie and show

Revision ID: d9e4b7c1a2f6
Revises: c4d2f8a1b9e3
Create Date: 2026-12-19

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d9e4b7c1a2f6"
down_revision: Union[str, None] = "c4d2f8a1b9e3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "movie",
        sa.Column("metadata_translations", sa.JSON(), nullable=True),
    )
    op.add_column(
        "show",
        sa.Column("metadata_translations", sa.JSON(), nullable=True),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("show", "metadata_translations")
    op.drop_column("movie", "metadata_translations")
