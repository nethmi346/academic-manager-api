from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.deps import get_db

router = APIRouter(prefix="/timetable", tags=["Timetable"])


@router.get("", response_model=list[schemas.TimetableRead])
def list_timetable(
    semester_id: int = Query(...),
    db: Session = Depends(get_db),
) -> list[models.TimetableEntry]:
    stmt = (
        select(models.TimetableEntry)
        .where(models.TimetableEntry.semester_id == semester_id)
        .order_by(models.TimetableEntry.day_of_week, models.TimetableEntry.start_time)
    )
    return db.scalars(stmt).all()


@router.post("", response_model=schemas.TimetableRead, status_code=status.HTTP_201_CREATED)
def create_timetable_entry(
    payload: schemas.TimetableCreate,
    db: Session = Depends(get_db),
) -> models.TimetableEntry:
    crud.get_semester_or_404(db, payload.semester_id)
    if payload.subject_id is not None:
        crud.get_subject_or_404(db, payload.subject_id)

    entry = models.TimetableEntry(**payload.model_dump())
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.put("/{entry_id}", response_model=schemas.TimetableRead)
def update_timetable_entry(
    entry_id: int,
    payload: schemas.TimetableUpdate,
    db: Session = Depends(get_db),
) -> models.TimetableEntry:
    entry = crud.get_timetable_or_404(db, entry_id)
    update_data = payload.model_dump(exclude_unset=True)

    if "semester_id" in update_data and update_data["semester_id"] is not None:
        crud.get_semester_or_404(db, update_data["semester_id"])
    if "subject_id" in update_data and update_data["subject_id"] is not None:
        crud.get_subject_or_404(db, update_data["subject_id"])

    for field, value in update_data.items():
        setattr(entry, field, value)

    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_timetable_entry(entry_id: int, db: Session = Depends(get_db)) -> Response:
    entry = crud.get_timetable_or_404(db, entry_id)
    db.delete(entry)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
