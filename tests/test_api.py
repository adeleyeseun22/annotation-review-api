from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from annotation_review_api.database import get_session
from annotation_review_api.main import app


@pytest.fixture(name="session")
def session_fixture() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session) -> Generator[TestClient, None, None]:
    def get_test_session() -> Generator[Session, None, None]:
        yield session

    app.dependency_overrides[get_session] = get_test_session

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


def test_health_check(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_annotation_task(client: TestClient) -> None:
    response = client.post(
        "/tasks",
        json={
            "task_id": "T001",
            "text": "Classify the sentiment of this text.",
            "metadata": {"source": "sample"},
        },
    )

    data = response.json()

    assert response.status_code == 201
    assert data["task_id"] == "T001"
    assert data["text"] == "Classify the sentiment of this text."
    assert data["metadata"] == {"source": "sample"}


def test_submit_and_review_annotation(client: TestClient) -> None:
    client.post(
        "/tasks",
        json={
            "task_id": "T002",
            "text": "This service is excellent.",
            "metadata": {"task_type": "sentiment"},
        },
    )

    submission_response = client.post(
        "/tasks/T002/submissions",
        json={
            "annotator_id": "A001",
            "label": "positive",
            "confidence": 0.95,
        },
    )

    submission_data = submission_response.json()
    submission_id = submission_data["id"]

    review_response = client.post(
        f"/submissions/{submission_id}/review",
        json={
            "reviewer_id": "R001",
            "decision": "approved",
            "comments": "Correct annotation.",
        },
    )

    reviewed_submission_response = client.get(f"/submissions/{submission_id}")
    reviewed_submission_data = reviewed_submission_response.json()

    assert submission_response.status_code == 201
    assert review_response.status_code == 201
    assert review_response.json()["decision"] == "approved"
    assert reviewed_submission_data["review_status"] == "approved"


def test_annotator_quality_scores(client: TestClient) -> None:
    client.post(
        "/tasks",
        json={
            "task_id": "T003",
            "text": "This response is unclear.",
            "metadata": {"task_type": "sentiment"},
        },
    )

    client.post(
        "/tasks/T003/submissions",
        json={
            "annotator_id": "A002",
            "label": "neutral",
            "confidence": 0.60,
        },
    )

    response = client.get("/quality/annotators")
    data = response.json()

    assert response.status_code == 200
    assert len(data) == 1
    assert data[0]["annotator_id"] == "A002"
    assert data[0]["low_confidence_submissions"] == 1
    assert data[0]["quality_score"] == 0.0