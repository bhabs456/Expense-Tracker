"""Add the next-month budget choice and move upcoming renewals to calendar dates."""

from calendar import monthrange
from datetime import date, timedelta

from alembic import op
import sqlalchemy as sa

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def add_months(day, count):
    year, month = divmod(day.year * 12 + day.month - 1 + count, 12)
    return date(year, month + 1, min(day.day, monthrange(year, month + 1)[1]))


def upgrade():
    for table in ("expenses", "subscriptions"):
        op.add_column(
            table,
            sa.Column(
                "next_month_budget", sa.Boolean(), nullable=False, server_default=sa.false()
            ),
        )
    subscriptions = sa.table(
        "subscriptions",
        sa.column("id", sa.Integer()),
        sa.column("start_date", sa.Date()),
        sa.column("first_billing_date", sa.Date()),
        sa.column("billing_months", sa.Integer()),
        sa.column("one_cycle", sa.Boolean()),
    )
    occurrences = sa.table(
        "subscription_occurrences",
        sa.column("subscription_id", sa.Integer()),
        sa.column("billing_date", sa.Date()),
    )
    connection = op.get_bind()
    for row in connection.execute(sa.select(subscriptions)).mappings().all():
        start, first = row["start_date"], row["first_billing_date"]
        processed = set(
            connection.scalars(
                sa.select(occurrences.c.billing_date).where(
                    occurrences.c.subscription_id == row["id"]
                )
            )
        )
        # Only the default "+30 days" date after a first payment moves, and only
        # before it has been charged. Dates the user chose stay as chosen.
        if (
            not row["one_cycle"]
            and first == start + timedelta(days=30 * row["billing_months"])
            and processed == {start}
        ):
            connection.execute(
                subscriptions.update()
                .where(subscriptions.c.id == row["id"])
                .values(first_billing_date=add_months(start, row["billing_months"]))
            )


def downgrade():
    # Renewal dates stay on their calendar schedule; the old code accepts them.
    for table in ("expenses", "subscriptions"):
        op.drop_column(table, "next_month_budget")
