from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.connection import get_db
from models.books import Book
from schemas.book import BookCreate, BookResponse

router = APIRouter(
    prefix="/books",
    tags=["Books"]
)


# CREATE BOOK
@router.post("/", response_model=BookResponse)
def create_book(book: BookCreate, db: Session = Depends(get_db)):

    existing_book = db.query(Book).filter(
        Book.isbn == book.isbn
    ).first()

    if existing_book:
        raise HTTPException(
            status_code=400,
            detail="Book with this ISBN already exists"
        )

    new_book = Book(
        title=book.title,
        author=book.author,
        isbn=book.isbn,
        quantity=book.quantity,
        available_quantity=book.quantity
    )
    
    # SAVE THE NEW BOOK IN DATABASE
    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book


# GET ALL BOOKS
@router.get("/", response_model=list[BookResponse])
def get_books(db: Session = Depends(get_db)):

    books = db.query(Book).all()

    return books


# GET SINGLE BOOK
@router.get("/{book_id}", response_model=BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db)):

    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    return book


# UPDATE BOOK
@router.put("/{book_id}", response_model=BookResponse)
def update_book(book_id: int, updated_data: BookCreate, db: Session = Depends(get_db)):

    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    if updated_data.isbn != book.isbn:
        duplicate = db.query(Book).filter(
            Book.isbn == updated_data.isbn,
            Book.id != book_id
        ).first()

        if duplicate:
            raise HTTPException(status_code=400, detail="ISBN already exists")

    book.title = updated_data.title
    book.author = updated_data.author
    book.isbn = updated_data.isbn
    book.quantity = updated_data.quantity

    if book.available_quantity > updated_data.quantity:
        raise HTTPException(
            status_code=400,
            detail="Quantity cannot be less than currently issued books"
        )

    book.available_quantity = (
        updated_data.quantity - (book.quantity - book.available_quantity)
    )

    db.commit()
    db.refresh(book)

    return book


# DELETE BOOK
@router.delete("/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):

    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    if book.available_quantity != book.quantity:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete a book that is currently issued"
        )

    db.delete(book)
    db.commit()

    return {"message": "Book deleted successfully"}
