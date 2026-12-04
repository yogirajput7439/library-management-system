from pydantic import BaseModel, ConfigDict
from datetime import date

from typing import Optional

return_date: Optional[date] = None

class BorrowCreate(BaseModel):
    book_id: int
    member_id: int


class BorrowResponse(BaseModel):
    id: int
    book_id: int
    member_id: int
    issue_date: date
    due_date: date
    return_date: Optional[date] = None
    status: str
    fine: int

    model_config = ConfigDict(from_attributes=True)