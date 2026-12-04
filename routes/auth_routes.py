from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
import jwt
import os

from database.connection import get_db
from models.admin import Admin
from schemas.admin import AdminCreate
from core.security import (
    hash_password,
    verify_password,
    create_access_token
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login"
)



# ADMIN REGISTRATION
@router.post("/register")
def register_admin(data: AdminCreate, db: Session = Depends(get_db)):

    existing = db.query(Admin).filter(
        (Admin.username == data.username) |
        (Admin.email == data.email)
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Admin already exists")

    admin = Admin(
        username=data.username,
        email=data.email,
        hashed_password=hash_password(data.password)
    )

    db.add(admin)
    db.commit()
    db.refresh(admin)

    return {
        "message": "Admin registered successfully",
        "username": admin.username
    }


# ADMIN LOGIN
@router.post("/login")
def login_admin(
    data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    admin = db.query(Admin).filter(
        Admin.username == data.username
    ).first()

    if not admin or not verify_password(
        data.password,
        admin.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    token = create_access_token({
        "sub": admin.username
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }

# GET CURRENT ADMIN
def get_current_admin(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):

    secret_key = os.getenv("SECRET_KEY")
    algorithm = os.getenv("ALGORITHM", "HS256")

    try:
        payload = jwt.decode(
            token,
            secret_key,
            algorithms=[algorithm]
        )

        username = payload.get("sub")

        if not username:
            raise HTTPException(status_code=401, detail="Invalid token")

    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

    admin = db.query(Admin).filter(
        Admin.username == username
    ).first()

    if not admin:
        raise HTTPException(status_code=401, detail="Admin not found")

    return admin


@router.get("/me")
def get_admin_profile(admin: Admin = Depends(get_current_admin)):

    return {
        "id": admin.id,
        "username": admin.username,
        "email": admin.email
    }