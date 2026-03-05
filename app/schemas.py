from __future__ import annotations

from datetime import datetime, time
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models import AssignmentStatusEnum, AssignmentTypeEnum, MarkComponentEnum


class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class SubjectCreate(BaseModel):
    semester_id: int
    code: str = Field(max_length=20)
    name: str = Field(max_length=255)
    credits: int = Field(ge=0)
    lecturer: str | None = Field(default=None, max_length=255)


class SubjectUpdate(BaseModel):
    semester_id: int | None = None
    code: str | None = Field(default=None, max_length=20)
    name: str | None = Field(default=None, max_length=255)
    credits: int | None = Field(default=None, ge=0)
    lecturer: str | None = Field(default=None, max_length=255)


class SubjectRead(ORMBase):
    id: int
    semester_id: int
    code: str
    name: str
    credits: int
    lecturer: str | None = None


class AssignmentCreate(BaseModel):
    subject_id: int
    title: str = Field(max_length=255)
    type: AssignmentTypeEnum
    due_date: datetime
    weight: Decimal = Field(ge=0, le=100)


class AssignmentUpdate(BaseModel):
    subject_id: int | None = None
    title: str | None = Field(default=None, max_length=255)
    type: AssignmentTypeEnum | None = None
    due_date: datetime | None = None
    status: AssignmentStatusEnum | None = None
    weight: Decimal | None = Field(default=None, ge=0, le=100)


class AssignmentRead(ORMBase):
    id: int
    subject_id: int
    title: str
    type: AssignmentTypeEnum
    due_date: datetime
    status: AssignmentStatusEnum
    weight: Decimal


class MarkUpsert(BaseModel):
    subject_id: int
    component: MarkComponentEnum
    score: Decimal = Field(ge=0, le=100)
    weight: Decimal = Field(ge=0, le=100)


class MarkRead(ORMBase):
    id: int
    subject_id: int
    component: MarkComponentEnum
    score: Decimal
    weight: Decimal


class TimetableCreate(BaseModel):
    semester_id: int
    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time
    subject_id: int | None = None
    location: str | None = Field(default=None, max_length=255)


class TimetableUpdate(BaseModel):
    semester_id: int | None = None
    day_of_week: int | None = Field(default=None, ge=0, le=6)
    start_time: time | None = None
    end_time: time | None = None
    subject_id: int | None = None
    location: str | None = Field(default=None, max_length=255)


class TimetableRead(ORMBase):
    id: int
    semester_id: int
    day_of_week: int
    start_time: time
    end_time: time
    subject_id: int | None = None
    location: str | None = None


class SemesterGPASubject(BaseModel):
    subject_id: int
    final_mark: float
    grade: str
    grade_point: float


class SemesterGPAResponse(BaseModel):
    semester_gpa: float
    subjects: list[SemesterGPASubject]


class CGPAResponse(BaseModel):
    cgpa: float


class SubjectPerformanceItem(BaseModel):
    subject_id: int
    code: str
    name: str
    final_mark: float
    grade: str
    grade_point: float


class AssignmentStatusReport(BaseModel):
    semester_id: int
    total: int
    pending: int
    completed: int
    overdue: int
