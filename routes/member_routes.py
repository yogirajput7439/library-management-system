from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.connection import get_db
from models.member import Member
from schemas.member import MemberCreate, MemberResponse

router = APIRouter(
    prefix="/members",
    tags=["Members"]
)


# CREATE MEMBER
@router.post("/", response_model=MemberResponse)
def create_member(member: MemberCreate, db: Session = Depends(get_db)):

    existing_member = db.query(Member).filter(
        Member.email == member.email
    ).first()

    if existing_member:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    new_member = Member(
        name=member.name,
        email=member.email,
        phone=member.phone
    )

    db.add(new_member)
    db.commit()
    db.refresh(new_member)

    return new_member


# GET ALL MEMBERS
@router.get("/", response_model=list[MemberResponse])
def get_members(db: Session = Depends(get_db)):

    members = db.query(Member).all()

    return members


# GET MEMBER BY ID
@router.get("/{member_id}", response_model=MemberResponse)
def get_member(member_id: int, db: Session = Depends(get_db)):

    member = db.query(Member).filter(
        Member.id == member_id
    ).first()

    if not member:
        raise HTTPException(
            status_code=404,
            detail="Member not found"
        )

    return member


# UPDATE MEMBER
@router.put("/{member_id}", response_model=MemberResponse)
def update_member(
    member_id: int,
    updated_data: MemberCreate,
    db: Session = Depends(get_db)
):

    member = db.query(Member).filter(
        Member.id == member_id
    ).first()

    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    duplicate = db.query(Member).filter(
        Member.email == updated_data.email,
        Member.id != member_id
    ).first()

    if duplicate:
        raise HTTPException(status_code=400, detail="Email already registered")

    member.name = updated_data.name
    member.email = updated_data.email
    member.phone = updated_data.phone

    db.commit()
    db.refresh(member)

    return member


# DELETE MEMBER
@router.delete("/{member_id}")
def delete_member(member_id: int, db: Session = Depends(get_db)):

    member = db.query(Member).filter(
        Member.id == member_id
    ).first()

    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    db.delete(member)
    db.commit()

    return {"message": "Member deleted successfully"}