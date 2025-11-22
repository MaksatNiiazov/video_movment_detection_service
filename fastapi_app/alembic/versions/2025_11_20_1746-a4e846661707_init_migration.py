"""init_migration

Revision ID: a4e846661707
Revises:
Create Date: 2025-11-20 17:46:48.843793

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "a4e846661707"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "video_analyses",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("filename", sa.String(length=255), nullable=False),
        sa.Column("movement_detected", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("processing_time_seconds", sa.Float(), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_video_analyses")),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("video_analyses")
