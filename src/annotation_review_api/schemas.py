from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    task_id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    metadata: dict[str, Any] = Field(default_factory=dict)


class TaskRead(BaseModel):
    id: int
    task_id: str
    text: str
    metadata: dict[str, Any]
    created_at: datetime


class SubmissionCreate(BaseModel):
    annotator_id: str = Field(min_length=1)
    label: str = Field(min_length=1)
    confidence: float = Field(ge=0, le=1)


class SubmissionRead(BaseModel):
    id: int
    task_db_id: int
    annotator_id: str
    label: str
    confidence: float
    review_status: str
    created_at: datetime


class ReviewCreate(BaseModel):
    reviewer_id: str = Field(min_length=1)
    decision: str = Field(pattern="^(approved|rejected)$")
    comments: str | None = None


class ReviewRead(BaseModel):
    id: int
    submission_id: int
    reviewer_id: str
    decision: str
    comments: str | None
    created_at: datetime


class AnnotatorQualityRead(BaseModel):
    annotator_id: str
    total_submissions: int
    approved_submissions: int
    pending_submissions: int
    rejected_submissions: int
    low_confidence_submissions: int
    average_confidence: float
    quality_score: float