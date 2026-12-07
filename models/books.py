# sql database 

from sqlalchemy import Column, Integer, String
from database.connection import Base


class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    author = Column(String(100), nullable=False)
    isbn = Column(String(20), unique=True, nullable=False)
    quantity = Column(Integer, default=1)
    available_quantity = Column(Integer, default=1)


