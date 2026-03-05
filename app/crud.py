from __future__ import annotations

from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app import models, schemas
from app.core.grading import calculate_final_mark, grade_and_point


def get_semester_or_404(db: Session, semester_id: int) -> models.Semester:
    semester = db.get(models.Semester, semester_id)
    if semester is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Semester {semester_id} not found.",
        )
    return semester


def get_subject_or_404(db: Session, subject_id: int) -> models.Subject:
    subject = db.get(models.Subject, subject_id)
    if subject is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Subject {subject_id} not found.",
        )
    return subject


def get_assignment_or_404(db: Session, assignment_id: int) -> models.Assignment:
    assignment = db.get(models.Assignment, assignment_id)
    if assignment is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Assignment {assignment_id} not found.",
        )
    return assignment


def get_timetable_or_404(db: Session, entry_id: int) -> models.TimetableEntry:
    entry = db.get(models.TimetableEntry, entry_id)
    if entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Timetable entry {entry_id} not found.",
        )
    return entry


def compute_semester_gpa(db: Session, semester_id: int) -> schemas.SemesterGPAResponse:
    get_semester_or_404(db, semester_id)

    stmt = (
        select(models.Subject)
        .where(models.Subject.semester_id == semester_id)
        .options(joinedload(models.Subject.marks))
        .order_by(models.Subject.id)
    )
    subjects = db.scalars(stmt).unique().all()

    subject_rows: list[schemas.SemesterGPASubject] = []
    total_points = 0.0
    total_credits = 0

    for subject in subjects:
        final_mark = calculate_final_mark(subject.marks)
        grade, grade_point = grade_and_point(final_mark)
        subject_rows.append(
            schemas.SemesterGPASubject(
                subject_id=subject.id,
                final_mark=final_mark,
                grade=grade,
                grade_point=grade_point,
            )
        )
        total_points += grade_point * subject.credits
        total_credits += subject.credits

    semester_gpa = round(total_points / total_credits, 2) if total_credits else 0.0
    return schemas.SemesterGPAResponse(semester_gpa=semester_gpa, subjects=subject_rows)


def compute_cgpa(db: Session) -> float:
    stmt = select(models.Subject).options(joinedload(models.Subject.marks))
    subjects = db.scalars(stmt).unique().all()

    total_points = 0.0
    total_credits = 0
    for subject in subjects:
        final_mark = calculate_final_mark(subject.marks)
        _, grade_point = grade_and_point(final_mark)
        total_points += grade_point * subject.credits
        total_credits += subject.credits

    return round(total_points / total_credits, 2) if total_credits else 0.0


def list_subject_performance(db: Session, semester_id: int) -> list[schemas.SubjectPerformanceItem]:
    get_semester_or_404(db, semester_id)

    stmt = (
        select(models.Subject)
        .where(models.Subject.semester_id == semester_id)
        .options(joinedload(models.Subject.marks))
        .order_by(models.Subject.code)
    )
    subjects = db.scalars(stmt).unique().all()

    performance: list[schemas.SubjectPerformanceItem] = []
    for subject in subjects:
        final_mark = calculate_final_mark(subject.marks)
        grade, grade_point = grade_and_point(final_mark)
        performance.append(
            schemas.SubjectPerformanceItem(
                subject_id=subject.id,
                code=subject.code,
                name=subject.name,
                final_mark=final_mark,
                grade=grade,
                grade_point=grade_point,
            )
        )
    return performance


def get_assignment_status_report(db: Session, semester_id: int) -> schemas.AssignmentStatusReport:
    get_semester_or_404(db, semester_id)

    stmt = (
        select(models.Assignment)
        .join(models.Subject, models.Subject.id == models.Assignment.subject_id)
        .where(models.Subject.semester_id == semester_id)
    )
    assignments = db.scalars(stmt).all()
    now = datetime.utcnow()

    pending = 0
    completed = 0
    overdue = 0

    for assignment in assignments:
        if assignment.status == models.AssignmentStatusEnum.COMPLETED:
            completed += 1
        elif assignment.due_date < now:
            overdue += 1
        else:
            pending += 1

    return schemas.AssignmentStatusReport(
        semester_id=semester_id,
        total=len(assignments),
        pending=pending,
        completed=completed,
        overdue=overdue,
    )
