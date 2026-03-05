from __future__ import annotations

import enum
from datetime import date, datetime, time
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Numeric,
    SmallInteger,
    String,
    Time,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AssignmentTypeEnum(str, enum.Enum):
    QUIZ = "QUIZ"
    ASSIGNMENT = "ASSIGNMENT"
    LAB = "LAB"
    PROJECT = "PROJECT"
    OTHER = "OTHER"


class AssignmentStatusEnum(str, enum.Enum):
    PENDING = "PENDING"
    COMPLETED = "COMPLETED"


class MarkComponentEnum(str, enum.Enum):
    QUIZ = "QUIZ"
    ASSIGNMENT = "ASSIGNMENT"
    MID = "MID"
    FINAL = "FINAL"


class Semester(Base):
    __tablename__ = "semesters"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    is_current: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("0")
    )

    subjects: Mapped[list["Subject"]] = relationship(
        back_populates="semester", cascade="all, delete-orphan"
    )
    timetable_entries: Mapped[list["TimetableEntry"]] = relationship(
        back_populates="semester", cascade="all, delete-orphan"
    )


class Subject(Base):
    __tablename__ = "subjects"
    __table_args__ = (UniqueConstraint("semester_id", "code", name="uq_subjects_semester_code"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    semester_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("semesters.id", ondelete="CASCADE"),
        nullable=False,
    )
    code: Mapped[str] = mapped_column(String(20), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    credits: Mapped[int] = mapped_column(nullable=False)
    lecturer: Mapped[str | None] = mapped_column(String(255), nullable=True)

    semester: Mapped[Semester] = relationship(back_populates="subjects")
    assignments: Mapped[list["Assignment"]] = relationship(
        back_populates="subject", cascade="all, delete-orphan"
    )
    marks: Mapped[list["Mark"]] = relationship(
        back_populates="subject", cascade="all, delete-orphan"
    )
    timetable_entries: Mapped[list["TimetableEntry"]] = relationship(
        back_populates="subject", passive_deletes=True
    )


class Assignment(Base):
    __tablename__ = "assignments"
    __table_args__ = (Index("ix_assignments_status_due_date", "status", "due_date"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    subject_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[AssignmentTypeEnum] = mapped_column(
        Enum(AssignmentTypeEnum, name="assignment_type_enum"),
        nullable=False,
    )
    due_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[AssignmentStatusEnum] = mapped_column(
        Enum(AssignmentStatusEnum, name="assignment_status_enum"),
        nullable=False,
        default=AssignmentStatusEnum.PENDING,
        server_default=AssignmentStatusEnum.PENDING.value,
    )
    weight: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)

    subject: Mapped[Subject] = relationship(back_populates="assignments")


class Mark(Base):
    __tablename__ = "marks"
    __table_args__ = (
        UniqueConstraint("subject_id", "component", name="uq_marks_subject_component"),
        CheckConstraint("score BETWEEN 0 AND 100", name="ck_marks_score_range"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    subject_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("subjects.id", ondelete="CASCADE"),
        nullable=False,
    )
    component: Mapped[MarkComponentEnum] = mapped_column(
        Enum(MarkComponentEnum, name="mark_component_enum"),
        nullable=False,
    )
    score: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    weight: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)

    subject: Mapped[Subject] = relationship(back_populates="marks")


class TimetableEntry(Base):
    __tablename__ = "timetable_entries"
    __table_args__ = (
        Index(
            "ix_timetable_entries_semester_day_start",
            "semester_id",
            "day_of_week",
            "start_time",
        ),
        CheckConstraint("day_of_week BETWEEN 0 AND 6", name="ck_timetable_day_of_week"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    semester_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("semesters.id", ondelete="CASCADE"),
        nullable=False,
    )
    day_of_week: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    subject_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("subjects.id", ondelete="SET NULL"),
        nullable=True,
    )
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)

    semester: Mapped[Semester] = relationship(back_populates="timetable_entries")
    subject: Mapped[Subject | None] = relationship(back_populates="timetable_entries")
