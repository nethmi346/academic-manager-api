from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud, schemas
from app.deps import get_db

router = APIRouter(tags=["GPA"])


@router.get("/gpa/semester/{semester_id}", response_model=schemas.SemesterGPAResponse)
def semester_gpa(semester_id: int, db: Session = Depends(get_db)) -> schemas.SemesterGPAResponse:
    return crud.compute_semester_gpa(db, semester_id)


@router.get("/cgpa", response_model=schemas.CGPAResponse)
def cgpa(db: Session = Depends(get_db)) -> schemas.CGPAResponse:
    return schemas.CGPAResponse(cgpa=crud.compute_cgpa(db))
