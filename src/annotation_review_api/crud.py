import json
from typing import Any

from sqlmodel import Session, select

from annotation_review_api.models import (
    AnnotationSubmission,
    AnnotationTask,
    ReviewDecision,
)
from annotation_review_api.schemas import ReviewCreate, SubmissionCreate, TaskCreate


def create_task(session: Session, task_in: TaskCreate) -> AnnotationTask | None:
    existing_task = session.exec(
        select(AnnotationTask).where(AnnotationTask.task_id == task_in.task_id)
    ).first()

    if existing_task:
        return None

    task = AnnotationTask(
        task_id=task_in.task_id,
        text=task_in.text,
        metadata_json=json.dumps(task_in.metadata),
    )

    session.add(task)
    session.commit()
    session.refresh(task)

    return task


def get_tasks(session: Session) -> list[AnnotationTask]:
    return list(session.exec(select(AnnotationTask)).all())


def get_task_by_public_id(session: Session, task_id: str) -> AnnotationTask | None:
    return session.exec(
        select(AnnotationTask).where(AnnotationTask.task_id == task_id)
    ).first()


def get_submission_by_id(
    session: Session,
    submission_id: int,
) -> AnnotationSubmission | None:
    return session.get(AnnotationSubmission, submission_id)


def create_submission(
    session: Session,
    task_id: str,
    submission_in: SubmissionCreate,
) -> AnnotationSubmission | None:
    task = get_task_by_public_id(session, task_id)

    if task is None or task.id is None:
        return None

    submission = AnnotationSubmission(
        task_db_id=task.id,
        annotator_id=submission_in.annotator_id,
        label=submission_in.label,
        confidence=submission_in.confidence,
        review_status="pending",
    )

    session.add(submission)
    session.commit()
    session.refresh(submission)

    return submission


def get_submissions(session: Session) -> list[AnnotationSubmission]:
    return list(session.exec(select(AnnotationSubmission)).all())


def review_submission(
    session: Session,
    submission_id: int,
    review_in: ReviewCreate,
) -> ReviewDecision | None:
    submission = get_submission_by_id(session, submission_id)

    if submission is None:
        return None

    submission.review_status = review_in.decision

    review = ReviewDecision(
        submission_id=submission_id,
        reviewer_id=review_in.reviewer_id,
        decision=review_in.decision,
        comments=review_in.comments,
    )

    session.add(review)
    session.add(submission)
    session.commit()
    session.refresh(review)

    return review


def get_reviews(session: Session) -> list[ReviewDecision]:
    return list(session.exec(select(ReviewDecision)).all())


def calculate_annotator_quality(session: Session) -> list[dict[str, Any]]:
    submissions = get_submissions(session)

    grouped: dict[str, list[AnnotationSubmission]] = {}

    for submission in submissions:
        grouped.setdefault(submission.annotator_id, []).append(submission)

    results: list[dict[str, Any]] = []

    for annotator_id, records in grouped.items():
        total_submissions = len(records)
        approved_submissions = sum(
            record.review_status == "approved" for record in records
        )
        pending_submissions = sum(record.review_status == "pending" for record in records)
        rejected_submissions = sum(
            record.review_status == "rejected" for record in records
        )
        low_confidence_submissions = sum(record.confidence < 0.70 for record in records)

        average_confidence = round(
            sum(record.confidence for record in records) / total_submissions,
            3,
        )

        penalty_count = rejected_submissions + low_confidence_submissions
        quality_score = round(
            max(0.0, 100 - ((penalty_count / total_submissions) * 100)),
            2,
        )

        results.append(
            {
                "annotator_id": annotator_id,
                "total_submissions": total_submissions,
                "approved_submissions": approved_submissions,
                "pending_submissions": pending_submissions,
                "rejected_submissions": rejected_submissions,
                "low_confidence_submissions": low_confidence_submissions,
                "average_confidence": average_confidence,
                "quality_score": quality_score,
            }
        )

    return sorted(results, key=lambda item: item["quality_score"])