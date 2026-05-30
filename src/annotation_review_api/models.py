from datetime import datetime

from sqlmodel import Field, SQLModel


class AnnotationTask(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    task_id: str = Field(index=True, unique=True)
    text: str
    metadata_json: str = Field(default="{}")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AnnotationSubmission(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    task_db_id: int = Field(foreign_key="annotationtask.id")
    annotator_id: str = Field(index=True)
    label: str
    confidence: float = Field(ge=0, le=1)
    review_status: str = Field(default="pending", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ReviewDecision(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    submission_id: int = Field(foreign_key="annotationsubmission.id")
    reviewer_id: str = Field(index=True)
    decision: str
    comments: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)