# SkyDeploy

A cloud infrastructure engineering project built using Terraform, Python, and AWS-compatible local infrastructure.

## BookStash

BookStash is the demonstration application used to test and validate the infrastructure.

## Current Features

- FastAPI application
- GET / endpoint
- GET /health endpoint

## Run Locally

    source .venv/bin/activate
    pip install -r requirements.txt
    uvicorn bookstash.app:app --reload

Open http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs
