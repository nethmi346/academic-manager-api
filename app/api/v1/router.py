from fastapi import APIRouter

from app.api.v1.endpoints import (
    assignments,
    gpa,
    health,
    marks,
    reports,
    subjects,
    timetable,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(subjects.router)
api_router.include_router(assignments.router)
api_router.include_router(assignments.deadlines_router)
api_router.include_router(marks.router)
api_router.include_router(gpa.router)
api_router.include_router(timetable.router)
api_router.include_router(reports.router)
