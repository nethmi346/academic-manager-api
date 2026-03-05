from fastapi import APIRouter, Body, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.deps import get_db

router = APIRouter(tags=["Marks"])


@router.get("/marks", response_model=list[schemas.MarkRead])
def list_marks(
    subject_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[models.Mark]:
    stmt = select(models.Mark).order_by(models.Mark.subject_id, models.Mark.component)
    if subject_id is not None:
        stmt = stmt.where(models.Mark.subject_id == subject_id)
    return db.scalars(stmt).all()


@router.put("/marks", response_model=list[schemas.MarkRead])
def upsert_marks(
    payload: list[schemas.MarkUpsert] = Body(default_factory=list),
    db: Session = Depends(get_db),
) -> list[models.Mark]:
    if not payload:
        return []

    pair_set: set[tuple[int, str]] = set()
    for item in payload:
        pair = (item.subject_id, item.component.value)
        if pair in pair_set:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Duplicate marks for the same subject/component in request body.",
            )
        pair_set.add(pair)

    subject_ids = {item.subject_id for item in payload}
    existing_subject_ids = set(
        db.scalars(select(models.Subject.id).where(models.Subject.id.in_(subject_ids))).all()
    )
    missing_subject_ids = sorted(subject_ids - existing_subject_ids)
    if missing_subject_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Subjects not found: {missing_subject_ids}",
        )

    result_marks: list[models.Mark] = []
    for item in payload:
        stmt = select(models.Mark).where(
            models.Mark.subject_id == item.subject_id,
            models.Mark.component == item.component,
        )
        mark = db.scalar(stmt)
        if mark is None:
            mark = models.Mark(**item.model_dump())
            db.add(mark)
        else:
            mark.score = item.score
            mark.weight = item.weight
        result_marks.append(mark)

    db.commit()
    for mark in result_marks:
        db.refresh(mark)
    return result_marks
