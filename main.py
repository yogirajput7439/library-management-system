from fastapi.staticfiles import StaticFiles


from fastapi import FastAPI

from database.connection import Base, engine
from models.books import Book
from models.member import Member
from models.borrow import BorrowRecord

app = FastAPI(
    title="Library Management System",
    description="Library Management API",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {
        "message": "Welcome to Library Management System",
        "status": "Running Successfully"
    }

from routes.books_routes import router as book_router
from routes.member_routes import router as member_router
from routes.borrow_routes import router as borrow_router

app.include_router(book_router)
app.include_router(member_router)
app.include_router(borrow_router)

from models.admin import Admin
from routes.auth_routes import router as auth_router

app.include_router(auth_router)

from database.connection import engine, Base

# Import all models
from models.books import Book
from models.member import Member
from models.borrow import BorrowRecord
from models.admin import Admin

# Create all database tables
Base.metadata.create_all(bind=engine)

app.mount(
    "/dashboard",
    StaticFiles(directory="../frontend", html=True),
    name="frontend"
)
