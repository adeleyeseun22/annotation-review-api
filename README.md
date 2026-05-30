![Python CI](https://github.com/adeleyeseun22/annotation-review-api/actions/workflows/ci.yml/badge.svg)

# Annotation Review API

A production-style FastAPI backend for managing AI annotation tasks, annotation submissions, reviewer decisions, and annotator quality scoring.

This project demonstrates backend engineering for AI data workflows, including task creation, annotation submission, review management, database-backed APIs, automated testing, and quality scoring.

---

## Why This Project Matters

AI teams rely on high-quality annotation workflows to train, evaluate, and improve models. Annotation data often needs to be reviewed, approved, rejected, and monitored for quality before it can be trusted.

This API provides a simple backend system for managing annotation review workflows and tracking annotator quality.

---

## Features

- Create annotation tasks
- List annotation tasks
- Retrieve individual tasks
- Submit annotations for tasks
- List annotation submissions
- Retrieve individual submissions
- Review submissions as approved or rejected
- Store reviewer decisions and comments
- Track annotator-level quality scores
- SQLite database support
- Interactive Swagger documentation
- Automated API tests with pytest
- Clean `src/` Python project structure

---

## Tech Stack

- Python
- FastAPI
- SQLModel
- SQLite
- Pydantic
- Pytest
- HTTPX
- Uvicorn
- Ruff
- Mypy

---

## Project Structure

```text
annotation-review-api/
│
├── src/
│   └── annotation_review_api/
│       ├── __init__.py
│       ├── main.py
│       ├── database.py
│       ├── models.py
│       ├── schemas.py
│       └── crud.py
│
├── tests/
│   └── test_api.py
│
├── README.md
├── requirements.txt
├── pyproject.toml
└── .gitignore