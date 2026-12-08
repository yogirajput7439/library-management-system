 # SQL Table For do operations 

from sqlalchemy import Column, Integer, Date, ForeignKey
from sqlalchemy import String
from database.connection import Base


class BorrowRecord(Base):
    __tablename__ = "borrow_records"

    id = Column(Integer, primary_key=True, index=True)

    book_id = Column(Integer, ForeignKey("books.id"), nullable=False)
    member_id = Column(Integer, ForeignKey("members.id"), nullable=False)

    issue_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=False)
    return_date = Column(Date, nullable=True)

    status = Column(String(20), default="issued")
    fine = Column(Integer, default=0)
