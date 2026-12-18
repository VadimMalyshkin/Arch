"""Таблицы БД, которые нужны срезу UC-04. Полная модель данных показана в ERD (docs/db-classes.puml)."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import JSON, ForeignKey, Numeric, SmallInteger, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.types import DateTime


class Base(DeclarativeBase):
    type_annotation_map = {datetime: DateTime(timezone=True)}


class UserRow(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str | None] = mapped_column(String(255))
    yandex_id: Mapped[str | None] = mapped_column(String(64), unique=True)
    role: Mapped[str] = mapped_column(String(16))
    pd_consent_at: Mapped[datetime]
    training_consent: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime]


class ExerciseRow(Base):
    __tablename__ = "exercises"

    id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True)
    name: Mapped[str] = mapped_column(String(64))
    config: Mapped[dict] = mapped_column(JSON().with_variant(JSONB, "postgresql"))
    is_active: Mapped[bool] = mapped_column(default=True)


class ReferenceRow(Base):
    __tablename__ = "reference_repetitions"
    __table_args__ = (UniqueConstraint("user_id", "exercise_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    exercise_id: Mapped[int] = mapped_column(SmallInteger, ForeignKey("exercises.id"))
    video_key: Mapped[str] = mapped_column(String(512), unique=True)
    created_at: Mapped[datetime]


class AnalysisRow(Base):
    __tablename__ = "analyses"

    id: Mapped[UUID] = mapped_column(primary_key=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    exercise_id: Mapped[int] = mapped_column(SmallInteger, ForeignKey("exercises.id"))
    video_key: Mapped[str] = mapped_column(String(512), unique=True)
    video_duration_s: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    status: Mapped[str] = mapped_column(String(16))
    compare_with_reference: Mapped[bool]
    created_at: Mapped[datetime]
    finished_at: Mapped[datetime | None]
