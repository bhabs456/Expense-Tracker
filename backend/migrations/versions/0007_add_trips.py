"""Add trips and optional trip pins."""

from alembic import op
import sqlalchemy as sa

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "trips",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("destination", sa.String(length=200), nullable=False, server_default=""),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=True),
        sa.Column("budget", sa.Numeric(14, 2), nullable=True),
        sa.Column("notes", sa.String(length=2000), nullable=False, server_default=""),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="planned"),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("name"),
        sa.CheckConstraint("status IN ('planned','active','completed','archived')"),
        sa.CheckConstraint("budget IS NULL OR budget >= 0"),
        sa.CheckConstraint("end_date IS NULL OR end_date >= start_date"),
    )
    with op.batch_alter_table("expenses") as batch:
        batch.add_column(sa.Column("trip_id", sa.Integer(), nullable=True))
        batch.create_foreign_key("fk_expenses_trip_id", "trips", ["trip_id"], ["id"], ondelete="SET NULL")
        batch.create_index("ix_expenses_trip_id", ["trip_id"])
    with op.batch_alter_table("savings_transactions") as batch:
        batch.add_column(sa.Column("trip_id", sa.Integer(), nullable=True))
        batch.create_foreign_key("fk_savings_transactions_trip_id", "trips", ["trip_id"], ["id"], ondelete="SET NULL")
        batch.create_index("ix_savings_transactions_trip_id", ["trip_id"])


def downgrade():
    with op.batch_alter_table("savings_transactions") as batch:
        batch.drop_index("ix_savings_transactions_trip_id")
        batch.drop_constraint("fk_savings_transactions_trip_id", type_="foreignkey")
        batch.drop_column("trip_id")
    with op.batch_alter_table("expenses") as batch:
        batch.drop_index("ix_expenses_trip_id")
        batch.drop_constraint("fk_expenses_trip_id", type_="foreignkey")
        batch.drop_column("trip_id")
    op.drop_table("trips")
