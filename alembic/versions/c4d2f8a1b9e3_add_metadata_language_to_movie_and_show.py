"""add metadata_language to movie and show

Revision ID: c4d2f8a1b9e3
Revises: b7c4e9a15d02
Create Date: 2026-12-19

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "c4d2f8a1b9e3"
down_revision: Union[str, None] = "b7c4e9a15d02"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "movie",
        sa.Column("metadata_language", sa.String(), nullable=True),
    )
    op.add_column(
        "show",
        sa.Column("metadata_language", sa.String(), nullable=True),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("show", "metadata_language")
    op.drop_column("movie", "metadata_language")
