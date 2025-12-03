from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all ORM models."""

    pass


# Import models here so Alembic and SQLAlchemy are aware of them
# when generating or running migrations.
from app.models.user import User  # noqa: F401
