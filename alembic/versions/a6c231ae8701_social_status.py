"""Restrict social match status without rewriting existing rows."""

from alembic import op

revision = "a6c231ae8701"
down_revision = "2ed13e8e90c7"


def upgrade() -> None:
    op.create_check_constraint(
        "ck_social_matches_status", "social_matches", "status IN ('active','closed')"
    )


def downgrade() -> None:
    op.drop_constraint("ck_social_matches_status", "social_matches", type_="check")
