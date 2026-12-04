from pydantic import BaseModel, ConfigDict, Field


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    author: str = Field(min_length=1, max_length=100)
    isbn: str = Field(min_length=1, max_length=20)
    quantity: int = Field(default=1, ge=1)


class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    quantity: int
    available_quantity: int

    model_config = ConfigDict(from_attributes=True)

