from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import crud, models, schemas
from app.deps import get_db

router = APIRouter(prefix="/subjects", tags=["Subjects"])


@router.get("", response_model=list[schemas.SubjectRead])
def list_subjects(
    semester_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[models.Subject]:
    stmt = select(models.Subject).order_by(models.Subject.code)
    if semester_id is not None:
        stmt = stmt.where(models.Subject.semester_id == semester_id)
    return db.scalars(stmt).all()


@router.post("", response_model=schemas.SubjectRead, status_code=status.HTTP_201_CREATED)
def create_subject(
    payload: schemas.SubjectCreate,
    db: Session = Depends(get_db),
) -> models.Subject:
    crud.get_semester_or_404(db, payload.semester_id)

    subject = models.Subject(**payload.model_dump())
    db.add(subject)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subject code must be unique within the semester.",
        ) from exc
    db.refresh(subject)
    return subject


@router.put("/{subject_id}", response_model=schemas.SubjectRead)
def update_subject(
    subject_id: int,
    payload: schemas.SubjectUpdate,
    db: Session = Depends(get_db),
) -> models.Subject:
    subject = crud.get_subject_or_404(db, subject_id)
    update_data = payload.model_dump(exclude_unset=True)

    if "semester_id" in update_data and update_data["semester_id"] is not None:
        crud.get_semester_or_404(db, update_data["semester_id"])

    for field, value in update_data.items():
        setattr(subject, field, value)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not update subject due to constraint violation.",
        ) from exc

    db.refresh(subject)
    return subject


@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(subject_id: int, db: Session = Depends(get_db)) -> Response:
    subject = crud.get_subject_or_404(db, subject_id)
    db.delete(subject)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
