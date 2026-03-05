from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app import crud, schemas
from app.deps import get_db

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/semester-gpa", response_model=schemas.SemesterGPAResponse)
def semester_gpa_report(
    semester_id: int = Query(...),
    db: Session = Depends(get_db),
) -> schemas.SemesterGPAResponse:
    return crud.compute_semester_gpa(db, semester_id)


@router.get("/subject-performance", response_model=list[schemas.SubjectPerformanceItem])
def subject_performance_report(
    semester_id: int = Query(...),
    db: Session = Depends(get_db),
) -> list[schemas.SubjectPerformanceItem]:
    return crud.list_subject_performance(db, semester_id)


@router.get("/assignment-status", response_model=schemas.AssignmentStatusReport)
def assignment_status_report(
    semester_id: int = Query(...),
    db: Session = Depends(get_db),
) -> schemas.AssignmentStatusReport:
    return crud.get_assignment_status_report(db, semester_id)
