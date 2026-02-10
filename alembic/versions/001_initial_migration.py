"""Initial migration - empty baseline.

Revision ID: 001
Revises:
Create Date: 2026-02-10

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "001"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Initial empty migration to establish baseline."""


def downgrade() -> None:
    """Downgrade from initial migration."""
