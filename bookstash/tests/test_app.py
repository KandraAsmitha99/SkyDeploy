
import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from bookstash.app import app
from bookstash.database import get_db


TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL")

if not TEST_DATABASE_URL:
    raise RuntimeError("TEST_DATABASE_URL is not configured")


test_engine = create_engine(
    TEST_DATABASE_URL,
    pool_pre_ping=True,
)

TestSessionLocal = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False,
)


@pytest.fixture(autouse=True)
def clean_database():
    with test_engine.begin() as connection:
        connection.execute(
            text("TRUNCATE TABLE books RESTART IDENTITY CASCADE")
        )
    yield


@pytest.fixture
def client():
    def override_get_db():
        db = TestSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to BookStash",
        "status": "running",
    }


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_get_books(client):
    response = client.get("/books")

    assert response.status_code == 200
    assert response.json() == []


def test_get_book(client):
    created = client.post(
        "/books",
        json={
            "title": "Test Book",
            "author": "Test Author",
            "genre": "Technology",
            "published_year": 2026,
            "isbn": "TEST-001",
        },
    )

    book_id = created.json()["id"]

    response = client.get(f"/books/{book_id}")

    assert response.status_code == 200
    assert response.json()["title"] == "Test Book"


def test_get_missing_book(client):
    response = client.get("/books/9999")

    assert response.status_code == 404


def test_create_book(client):
    response = client.post(
        "/books",
        json={
            "title": "Integration Testing",
            "author": "Test Author",
            "genre": "Technology",
            "published_year": 2026,
            "isbn": "TEST-002",
        },
    )

    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert response.json()["isbn"] == "TEST-002"


def test_duplicate_isbn(client):
    payload = {
        "title": "First Book",
        "author": "Test Author",
        "genre": "Technology",
        "published_year": 2026,
        "isbn": "DUPLICATE-001",
    }

    first_response = client.post("/books", json=payload)
    second_response = client.post("/books", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_invalid_book(client):
    response = client.post(
        "/books",
        json={
            "title": "",
            "author": "Test Author",
            "genre": "Technology",
            "published_year": 2026,
            "isbn": "INVALID-001",
        },
    )

    assert response.status_code == 422
