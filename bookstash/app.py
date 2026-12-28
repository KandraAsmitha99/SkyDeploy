
from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from bookstash.database import get_db
from bookstash.models import Book


app = FastAPI(title="BookStash")


class BookResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    genre: str
    published_year: int | None
    isbn: str


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=150)
    genre: str = Field(min_length=1, max_length=100)
    published_year: int | None = Field(default=None, ge=1, le=2100)
    isbn: str = Field(min_length=1, max_length=20)


@app.get("/")
def home():
    return {
        "message": "Welcome to BookStash",
        "status": "running",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/books", response_model=list[BookResponse])
def get_books(db: Session = Depends(get_db)):
    statement = select(Book).order_by(Book.id)
    return db.scalars(statement).all()


@app.get("/books/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):
    statement = select(Book).where(Book.id == book_id)
    book = db.scalar(statement)

    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


@app.post("/books", response_model=BookResponse, status_code=201)
def create_book(
    book_data: BookCreate,
    db: Session = Depends(get_db),
):
    book = Book(**book_data.model_dump())
    db.add(book)

    try:
        db.commit()
        db.refresh(book)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A book with this ISBN already exists",
        )

    return book
