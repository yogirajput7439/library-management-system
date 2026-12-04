from pydantic import BaseModel, ConfigDict
from datetime import date


class BorrowCreate(BaseModel):
    book_id: int
    member_id: int


class BorrowResponse(BaseModel):
    id: int
    book_id: int
    member_id: int
    issue_date: date
    due_date: date
    return_date: date | None
    status: str
    fine: int

    model_config = ConfigDict(from_attributes=True)