from __future__ import annotations

import argparse
import json
from datetime import date, datetime, time
from decimal import Decimal
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.database import SessionLocal


def parse_date(value: str | None) -> date | None:
    return date.fromisoformat(value) if value else None


def parse_datetime(value: str) -> datetime:
    return datetime.fromisoformat(value)


def parse_time(value: str) -> time:
    return time.fromisoformat(value)


def upsert_semesters(db: Session, rows: list[dict]) -> None:
    for row in rows:
        semester_id = row.get("id")
        semester = db.get(models.Semester, semester_id) if semester_id is not None else None

        if semester is None:
            semester = db.scalar(
                select(models.Semester).where(models.Semester.name == row["name"])
            )

        if semester is None:
            semester = models.Semester()
            if semester_id is not None:
                semester.id = int(semester_id)
            db.add(semester)

        semester.name = row["name"]
        semester.start_date = parse_date(row.get("start_date"))
        semester.end_date = parse_date(row.get("end_date"))
        semester.is_current = bool(row.get("is_current", False))

    db.flush()


def upsert_subjects(db: Session, rows: list[dict]) -> None:
    for row in rows:
        stmt = select(models.Subject).where(
            models.Subject.semester_id == int(row["semester_id"]),
            models.Subject.code == row["code"],
        )
        subject = db.scalar(stmt)

        if subject is None:
            subject = models.Subject(
                semester_id=int(row["semester_id"]),
                code=row["code"],
                name=row["name"],
                credits=int(row["credits"]),
                lecturer=row.get("lecturer"),
            )
            db.add(subject)
        else:
            subject.name = row["name"]
            subject.credits = int(row["credits"])
            subject.lecturer = row.get("lecturer")

    db.flush()


def get_subject(db: Session, semester_id: int, subject_code: str) -> models.Subject:
    subject = db.scalar(
        select(models.Subject).where(
            models.Subject.semester_id == semester_id,
            models.Subject.code == subject_code,
        )
    )
    if subject is None:
        raise ValueError(
            f"Seed data references unknown subject code '{subject_code}' "
            f"for semester_id={semester_id}."
        )
    return subject


def upsert_assignments(db: Session, rows: list[dict]) -> None:
    for row in rows:
        subject = get_subject(db, int(row["semester_id"]), row["subject_code"])

        stmt = select(models.Assignment).where(
            models.Assignment.subject_id == subject.id,
            models.Assignment.title == row["title"],
        )
        assignment = db.scalar(stmt)

        if assignment is None:
            assignment = models.Assignment(subject_id=subject.id, title=row["title"])
            db.add(assignment)

        assignment.type = models.AssignmentTypeEnum(row["type"])
        assignment.due_date = parse_datetime(row["due_date"])
        assignment.status = models.AssignmentStatusEnum(row.get("status", "PENDING"))
        assignment.weight = Decimal(str(row["weight"]))

    db.flush()


def upsert_marks(db: Session, rows: list[dict]) -> None:
    for row in rows:
        subject = get_subject(db, int(row["semester_id"]), row["subject_code"])

        stmt = select(models.Mark).where(
            models.Mark.subject_id == subject.id,
            models.Mark.component == models.MarkComponentEnum(row["component"]),
        )
        mark = db.scalar(stmt)

        if mark is None:
            mark = models.Mark(
                subject_id=subject.id,
                component=models.MarkComponentEnum(row["component"]),
                score=Decimal(str(row["score"])),
                weight=Decimal(str(row["weight"])),
            )
            db.add(mark)
        else:
            mark.score = Decimal(str(row["score"]))
            mark.weight = Decimal(str(row["weight"]))

    db.flush()


def upsert_timetable_entries(db: Session, rows: list[dict]) -> None:
    for row in rows:
        subject = get_subject(db, int(row["semester_id"]), row["subject_code"])

        stmt = select(models.TimetableEntry).where(
            models.TimetableEntry.semester_id == int(row["semester_id"]),
            models.TimetableEntry.day_of_week == int(row["day_of_week"]),
            models.TimetableEntry.start_time == parse_time(row["start_time"]),
            models.TimetableEntry.end_time == parse_time(row["end_time"]),
        )
        entry = db.scalar(stmt)

        if entry is None:
            entry = models.TimetableEntry(
                semester_id=int(row["semester_id"]),
                day_of_week=int(row["day_of_week"]),
                start_time=parse_time(row["start_time"]),
                end_time=parse_time(row["end_time"]),
            )
            db.add(entry)

        entry.subject_id = subject.id
        entry.location = row.get("location")

    db.flush()


def seed_from_file(seed_file: Path) -> None:
    payload = json.loads(seed_file.read_text(encoding="utf-8"))

    with SessionLocal() as db:
        try:
            upsert_semesters(db, payload.get("semesters", []))
            upsert_subjects(db, payload.get("subjects", []))
            upsert_assignments(db, payload.get("assignments", []))
            upsert_marks(db, payload.get("marks", []))
            upsert_timetable_entries(db, payload.get("timetable_entries", []))
            db.commit()
        except Exception:
            db.rollback()
            raise


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed initial data into academic_manager DB")
    parser.add_argument(
        "--file",
        default="seed/initial_data.json",
        help="Path to JSON seed file (default: seed/initial_data.json)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    seed_file = Path(args.file)
    if not seed_file.exists():
        raise FileNotFoundError(f"Seed file not found: {seed_file}")

    seed_from_file(seed_file)
    print(f"Seeded database using {seed_file}")


if __name__ == "__main__":
    main()
