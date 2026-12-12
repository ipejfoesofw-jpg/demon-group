"""Fix database_schema column to TEXT type for longer DDL storage."""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '2057dcd427e0'
down_revision: Union[str, None] = '8b3b137c3446'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Change database_schema from VARCHAR(100) to TEXT
    op.alter_column('projects', 'database_schema', type_=sa.Text(), existing_nullable=True)


def downgrade() -> None:
    # Revert to VARCHAR(100)
    op.alter_column('projects', 'database_schema', type_=sa.String(100), existing_nullable=True)