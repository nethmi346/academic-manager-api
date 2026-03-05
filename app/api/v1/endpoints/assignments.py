from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.deps import get_db

router = APIRouter(prefix="/assignments", tags=["Assignments"])
deadlines_router = APIRouter(prefix="/deadlines", tags=["Deadlines"])


@router.get("", response_model=list[schemas.AssignmentRead])
def list_assignments(
    subject_id: int | None = Query(default=None),
    status_filter: models.AssignmentStatusEnum | None = Query(default=None, alias="status"),
    from_date: datetime | None = Query(default=None, alias="from"),
    to_date: datetime | None = Query(default=None, alias="to"),
    db: Session = Depends(get_db),
) -> list[models.Assignment]:
    stmt = select(models.Assignment).order_by(models.Assignment.due_date)

    if subject_id is not None:
        stmt = stmt.where(models.Assignment.subject_id == subject_id)
    if status_filter is not None:
        stmt = stmt.where(models.Assignment.status == status_filter)
    if from_date is not None:
        stmt = stmt.where(models.Assignment.due_date >= from_date)
    if to_date is not None:
        stmt = stmt.where(models.Assignment.due_date <= to_date)

    return db.scalars(stmt).all()


@router.post("", response_model=schemas.AssignmentRead, status_code=status.HTTP_201_CREATED)
def create_assignment(
    payload: schemas.AssignmentCreate,
    db: Session = Depends(get_db),
) -> models.Assignment:
    crud.get_subject_or_404(db, payload.subject_id)

    assignment = models.Assignment(**payload.model_dump())
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


@router.put("/{assignment_id}", response_model=schemas.AssignmentRead)
def update_assignment(
    assignment_id: int,
    payload: schemas.AssignmentUpdate,
    db: Session = Depends(get_db),
) -> models.Assignment:
    assignment = crud.get_assignment_or_404(db, assignment_id)
    update_data = payload.model_dump(exclude_unset=True)

    if "subject_id" in update_data and update_data["subject_id"] is not None:
        crud.get_subject_or_404(db, update_data["subject_id"])

    for field, value in update_data.items():
        setattr(assignment, field, value)

    db.commit()
    db.refresh(assignment)
    return assignment


@router.post("/{assignment_id}/complete", response_model=schemas.AssignmentRead)
def complete_assignment(
    assignment_id: int,
    db: Session = Depends(get_db),
) -> models.Assignment:
    assignment = crud.get_assignment_or_404(db, assignment_id)
    assignment.status = models.AssignmentStatusEnum.COMPLETED
    db.commit()
    db.refresh(assignment)
    return assignment


@router.delete("/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_assignment(assignment_id: int, db: Session = Depends(get_db)) -> Response:
    assignment = crud.get_assignment_or_404(db, assignment_id)
    db.delete(assignment)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@deadlines_router.get("/upcoming", response_model=list[schemas.AssignmentRead])
def upcoming_deadlines(
    days: int = Query(default=14, ge=1),
    db: Session = Depends(get_db),
) -> list[models.Assignment]:
    now = datetime.utcnow()
    upper_bound = now + timedelta(days=days)
    stmt = (
        select(models.Assignment)
        .where(models.Assignment.status == models.AssignmentStatusEnum.PENDING)
        .where(models.Assignment.due_date >= now)
        .where(models.Assignment.due_date <= upper_bound)
        .order_by(models.Assignment.due_date)
    )
    return db.scalars(stmt).all()


@deadlines_router.get("/overdue", response_model=list[schemas.AssignmentRead])
def overdue_deadlines(db: Session = Depends(get_db)) -> list[models.Assignment]:
    now = datetime.utcnow()
    stmt = (
        select(models.Assignment)
        .where(models.Assignment.status == models.AssignmentStatusEnum.PENDING)
        .where(models.Assignment.due_date < now)
        .order_by(models.Assignment.due_date)
    )
    return db.scalars(stmt).all()
