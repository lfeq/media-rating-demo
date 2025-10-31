"""Update rating

Revision ID: 82b3e46f14b8
Revises: 46db43836ba1
Create Date: 2025-10-30 22:48:48.037520

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '82b3e46f14b8'
down_revision: Union[str, Sequence[str], None] = '46db43836ba1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Recreate the table and apply type changes in SQLite-safe way
    with op.batch_alter_table("ratings", recreate="always") as batch_op:
        batch_op.alter_column(
            "user_id",
            existing_type=sa.VARCHAR(),
            type_=sa.Uuid(),          # renders to CHAR on SQLite, real UUID on PG
            existing_nullable=False,
        )
        batch_op.alter_column(
            "media_content_id",
            existing_type=sa.VARCHAR(),
            type_=sa.Uuid(),
            existing_nullable=False,
        )

def downgrade() -> None:
    with op.batch_alter_table("ratings", recreate="always") as batch_op:
        batch_op.alter_column(
            "media_content_id",
            existing_type=sa.Uuid(),
            type_=sa.VARCHAR(),
            existing_nullable=False,
        )
        batch_op.alter_column(
            "user_id",
            existing_type=sa.Uuid(),
            type_=sa.VARCHAR(),
            existing_nullable=False,
        )
