"""Create the sentiment_labels table."""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sentiment_labels",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column(
            "item_id", sa.Integer, sa.ForeignKey("news_items.id"), nullable=False
        ),
        sa.Column("ticker", sa.String, nullable=False),
        sa.Column("label", sa.String),
        sa.Column("reason", sa.String(200), nullable=False),
        sa.Column("model", sa.String, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String, nullable=False),
        sa.UniqueConstraint("item_id", "ticker"),
    )


def downgrade() -> None:
    op.drop_table("sentiment_labels")
