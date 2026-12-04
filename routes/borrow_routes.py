from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date, timedelta

from database.connection import get_db
from models.books import Book
from models.member import Member
from models.borrow import BorrowRecord
from schemas.borrow import BorrowCreate, BorrowResponse

router = APIRouter(
    prefix="/borrow",
    tags=["Book Borrowing"]
)


# ISSUE BOOK
@router.post("/issue", response_model=BorrowResponse)
def issue_book(data: BorrowCreate, db: Session = Depends(get_db)):

    book = db.query(Book).filter(Book.id == data.book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    member = db.query(Member).filter(Member.id == data.member_id).first()

    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    if book.available_quantity <= 0:
        raise HTTPException(status_code=400, detail="Book not available")

    today = date.today()
    due_date = today + timedelta(days=14)

    record = BorrowRecord(
        book_id=data.book_id,
        member_id=data.member_id,
        issue_date=today,
        due_date=due_date,
        status="issued",
        fine=0
    )

    book.available_quantity -= 1

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


# RETURN BOOK
@router.post("/return/{record_id}", response_model=BorrowResponse)
def return_book(record_id: int, db: Session = Depends(get_db)):

    record = db.query(BorrowRecord).filter(
        BorrowRecord.id == record_id
    ).first()

    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    if record.status == "returned":
        raise HTTPException(status_code=400, detail="Book already returned")

    today = date.today()

    overdue_days = max((today - record.due_date).days, 0)

    fine_amount = overdue_days * 5

    book = db.query(Book).filter(Book.id == record.book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    record.return_date = today
    record.status = "returned"
    record.fine = fine_amount

    book.available_quantity += 1

    db.commit()
    db.refresh(record)

    return record


# VIEW BORROWING HISTORY
@router.get("/", response_model=list[BorrowResponse])
def get_borrow_records(db: Session = Depends(get_db)):

    records = db.query(BorrowRecord).all()

    return records