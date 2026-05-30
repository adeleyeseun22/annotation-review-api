import json
from collections.abc import AsyncGenerator
from typing import Annotated, Any

from fastapi import Depends, FastAPI, HTTPException
from sqlmodel import Session

from annotation_review_api.crud import (
    calculate_annotator_quality,
    create_submission,
    create_task,
    get_reviews,
    get_submission_by_id,
    get_submissions,
    get_task_by_public_id,
    get_tasks,
    review_submission,
)
from annotation_review_api.database import create_db_and_tables, get_session
from annotation_review_api.models import (
    AnnotationSubmission,
    AnnotationTask,
    ReviewDecision,
)
from annotation_review_api.schemas import (
    AnnotatorQualityRead,
    ReviewCreate,
    ReviewRead,
    SubmissionCreate,
    SubmissionRead,
    TaskCreate,
    TaskRead,
)

SessionDep = Annotated[Session, Depends(get_session)]


async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    create_db_and_tables()
    yield


app = FastAPI(
    title="Annotation Review API",
    description="Backend API for managing AI annotation tasks, submissions, reviews, and annotator quality scores.",
    version="0.1.0",
    lifespan=lifespan,
)


def serialize_task(task: AnnotationTask) -> TaskRead:
    return TaskRead(
        id=task.id or 0,
        task_id=task.task_id,
        text=task.text,
        metadata=json.loads(task.metadata_json),
        created_at=task.created_at,
    )


def serialize_submission(submission: AnnotationSubmission) -> SubmissionRead:
    return SubmissionRead(
        id=submission.id or 0,
        task_db_id=submission.task_db_id,
        annotator_id=submission.annotator_id,
        label=submission.label,
        confidence=submission.confidence,
        review_status=submission.review_status,
        created_at=submission.created_at,
    )


def serialize_review(review: ReviewDecision) -> ReviewRead:
    return ReviewRead(
        id=review.id or 0,
        submission_id=review.submission_id,
        reviewer_id=review.reviewer_id,
        decision=review.decision,
        comments=review.comments,
        created_at=review.created_at,
    )


@app.get("/")
def root() -> dict[str, str]:
    return {
        "message": "Annotation Review API",
        "status": "running",
    }


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "healthy"}


@app.post("/tasks", response_model=TaskRead, status_code=201)
def create_annotation_task(task_in: TaskCreate, session: SessionDep) -> TaskRead:
    task = create_task(session, task_in)

    if task is None:
        raise HTTPException(
            status_code=409,
            detail="Task with this task_id already exists.",
        )

    return serialize_task(task)


@app.get("/tasks", response_model=list[TaskRead])
def list_annotation_tasks(session: SessionDep) -> list[TaskRead]:
    tasks = get_tasks(session)
    return [serialize_task(task) for task in tasks]


@app.get("/tasks/{task_id}", response_model=TaskRead)
def get_annotation_task(task_id: str, session: SessionDep) -> TaskRead:
    task = get_task_by_public_id(session, task_id)

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found.")

    return serialize_task(task)


@app.post(
    "/tasks/{task_id}/submissions",
    response_model=SubmissionRead,
    status_code=201,
)
def submit_annotation(
    task_id: str,
    submission_in: SubmissionCreate,
    session: SessionDep,
) -> SubmissionRead:
    submission = create_submission(session, task_id, submission_in)

    if submission is None:
        raise HTTPException(status_code=404, detail="Task not found.")

    return serialize_submission(submission)


@app.get("/submissions", response_model=list[SubmissionRead])
def list_submissions(session: SessionDep) -> list[SubmissionRead]:
    submissions = get_submissions(session)
    return [serialize_submission(submission) for submission in submissions]


@app.get("/submissions/{submission_id}", response_model=SubmissionRead)
def get_submission(submission_id: int, session: SessionDep) -> SubmissionRead:
    submission = get_submission_by_id(session, submission_id)

    if submission is None:
        raise HTTPException(status_code=404, detail="Submission not found.")

    return serialize_submission(submission)


@app.post(
    "/submissions/{submission_id}/review",
    response_model=ReviewRead,
    status_code=201,
)
def review_annotation_submission(
    submission_id: int,
    review_in: ReviewCreate,
    session: SessionDep,
) -> ReviewRead:
    review = review_submission(session, submission_id, review_in)

    if review is None:
        raise HTTPException(status_code=404, detail="Submission not found.")

    return serialize_review(review)


@app.get("/reviews", response_model=list[ReviewRead])
def list_reviews(session: SessionDep) -> list[ReviewRead]:
    reviews = get_reviews(session)
    return [serialize_review(review) for review in reviews]


@app.get("/quality/annotators", response_model=list[AnnotatorQualityRead])
def list_annotator_quality(session: SessionDep) -> list[dict[str, Any]]:
    return calculate_annotator_quality(session)