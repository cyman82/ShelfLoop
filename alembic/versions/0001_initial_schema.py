"""initial schema

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-06-02
"""
from collections.abc import Sequence

from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

book_status = sa.Enum("AVAILABLE", "RENTED", name="book_status")
rental_status = sa.Enum("PENDING", "APPROVED", "REJECTED", "RETURNED", name="rental_status")


def upgrade() -> None:
    book_status.create(op.get_bind(), checkfirst=True)
    rental_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=120), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("society_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_society_id", "users", ["society_id"])

    op.create_table(
        "societies",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=True),
        sa.Column("created_by_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["created_by_id"], ["users.id"], ondelete="RESTRICT"),
    )
    op.create_index("ix_societies_created_by_id", "societies", ["created_by_id"])
    op.create_index("ix_societies_name", "societies", ["name"], unique=True)

    op.create_foreign_key(
        "fk_users_society_id_societies",
        "users",
        "societies",
        ["society_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.create_table(
        "books",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("isbn", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("authors", sa.String(length=500), nullable=True),
        sa.Column("publisher", sa.String(length=255), nullable=True),
        sa.Column("published_date", sa.String(length=40), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("thumbnail_url", sa.String(length=1000), nullable=True),
        sa.Column("status", book_status, nullable=False, server_default="AVAILABLE"),
        sa.Column("owner_id", sa.Integer(), nullable=False),
        sa.Column("society_id", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["owner_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["society_id"], ["societies.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("isbn", "owner_id", name="uq_books_isbn_owner_id"),
    )
    op.create_index("ix_books_isbn", "books", ["isbn"])
    op.create_index("ix_books_owner_id", "books", ["owner_id"])
    op.create_index("ix_books_society_id", "books", ["society_id"])
    op.create_index("ix_books_status", "books", ["status"])
    op.create_index("ix_books_title", "books", ["title"])

    op.create_table(
        "rentals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("book_id", sa.Integer(), nullable=False),
        sa.Column("requester_id", sa.Integer(), nullable=False),
        sa.Column("owner_id", sa.Integer(), nullable=False),
        sa.Column("status", rental_status, nullable=False, server_default="PENDING"),
        sa.Column("requested_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("returned_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["book_id"], ["books.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["owner_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["requester_id"], ["users.id"], ondelete="CASCADE"),
    )
    op.create_index("ix_rentals_book_id", "rentals", ["book_id"])
    op.create_index("ix_rentals_owner_id", "rentals", ["owner_id"])
    op.create_index("ix_rentals_requester_id", "rentals", ["requester_id"])
    op.create_index("ix_rentals_status", "rentals", ["status"])


def downgrade() -> None:
    op.drop_index("ix_rentals_status", table_name="rentals")
    op.drop_index("ix_rentals_requester_id", table_name="rentals")
    op.drop_index("ix_rentals_owner_id", table_name="rentals")
    op.drop_index("ix_rentals_book_id", table_name="rentals")
    op.drop_table("rentals")

    op.drop_index("ix_books_title", table_name="books")
    op.drop_index("ix_books_status", table_name="books")
    op.drop_index("ix_books_society_id", table_name="books")
    op.drop_index("ix_books_owner_id", table_name="books")
    op.drop_index("ix_books_isbn", table_name="books")
    op.drop_table("books")

    op.drop_constraint("fk_users_society_id_societies", "users", type_="foreignkey")
    op.drop_index("ix_societies_name", table_name="societies")
    op.drop_index("ix_societies_created_by_id", table_name="societies")
    op.drop_table("societies")

    op.drop_index("ix_users_society_id", table_name="users")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")

    rental_status.drop(op.get_bind(), checkfirst=True)
    book_status.drop(op.get_bind(), checkfirst=True)
