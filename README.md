
# SkyDeploy

A cloud infrastructure engineering project using Terraform, Python, Docker, and AWS-compatible local infrastructure.

**Status:** Application foundation in progress. Cloud infrastructure is not yet implemented.

## Project Overview

SkyDeploy is the infrastructure project.

BookStash is its demonstration workload: a FastAPI backend connected to PostgreSQL, with Redis available as a local service for future caching implementation.

## Current Architecture

```text
Developer
   |
   v
FastAPI (BookStash)
   |
   v
SQLAlchemy
   |
   v
PostgreSQL

Redis (running locally; caching not implemented yet)
```

## Technology Stack

- Python
- FastAPI
- SQLAlchemy
- PostgreSQL 16
- Redis 7
- Docker Compose
- Pytest
- Terraform (planned)

## Prerequisites

- Python 3.12+
- Docker Engine
- Docker Compose
- Git

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/KandraAsmitha99/SkyDeploy.git
cd SkyDeploy
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` if you want to change the local PostgreSQL password.

Never commit `.env`.

### 3. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Start PostgreSQL and Redis

Run from the project root:

```bash
docker compose --env-file .env -f local-dev/docker-compose.yml up -d
```

Check service health:

```bash
docker compose --env-file .env -f local-dev/docker-compose.yml ps
```

### 6. Initialize the database

Create the schema:

```bash
docker exec -i skydeploy-postgres \
psql -U bookstash -d bookstash \
< bookstash/database/schema.sql
```

Load sample data:

```bash
docker exec -i skydeploy-postgres \
psql -U bookstash -d bookstash \
< bookstash/database/seed.sql
```

The schema and seed scripts are designed to be safe to rerun.

### 7. Start the API

```bash
uvicorn bookstash.app:app --reload
```

API base URL:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome endpoint |
| GET | `/health` | Basic application health |
| GET | `/books` | List all books |
| GET | `/books/{book_id}` | Retrieve a book |
| POST | `/books` | Create a book |

### Example: Create a book

```bash
curl -X POST http://127.0.0.1:8000/books \
-H "Content-Type: application/json" \
-d '{
  "title": "Example Book",
  "author": "Example Author",
  "genre": "Technology",
  "published_year": 2026,
  "isbn": "EXAMPLE-001"
}'
```

Expected status: `201 Created`.

Duplicate ISBN: `409 Conflict`.

Missing book: `404 Not Found`.

## Running Tests

Activate the virtual environment and run:

```bash
pytest -v
```

The current tests cover the welcome and basic health endpoints.

Database-backed API integration tests are planned.

## Current Limitations

- Terraform infrastructure has not yet been implemented.
- Redis is running but application caching is not implemented.
- `/health` is a basic application health response, not a dependency-aware readiness check.
- Automated integration tests for book endpoints are pending.
- The application is not yet containerized.

## Roadmap

- [ ] Complete API integration tests
- [ ] Containerize BookStash
- [ ] Add automated database initialization
- [ ] Implement Redis caching
- [ ] Add GitHub Actions CI
- [ ] Implement Terraform networking infrastructure
- [ ] Validate infrastructure using LocalStack
- [ ] Deploy the application to cloud infrastructure
- [ ] Add monitoring and observability

## Project Goal

Build and validate reproducible cloud infrastructure, not merely a locally running API.
