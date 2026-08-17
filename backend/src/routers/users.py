from typing import List

from fastapi import APIRouter, Body, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from auth.utils import create_access_token, hash_password, verify_password
from database import UserORM, get_db


class UserCreateRequest(BaseModel):
    email: EmailStr
    password: str
    password_confirmation: str


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=List[dict])
async def get_users(db: Session = Depends(get_db)):
    users = db.query(UserORM).all()
    return [{"id": user.id, "email": user.email} for user in users]


@router.get("/{user_id}", response_model=dict)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    user = db.query(UserORM).filter(UserORM.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": user.id, "email": user.email}


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreateRequest = Body(...), db: Session = Depends(get_db)):
    existing_user = db.query(UserORM).filter(UserORM.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")

    if user.password != user.password_confirmation:
        raise HTTPException(status_code=400, detail="Passwords are different")

    hashed_password = hash_password(user.password)
    new_user = UserORM(email=user.email, password=hashed_password)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"id": new_user.id, "email": new_user.email}


@router.post("/login")
async def login_user(user: UserLoginRequest = Body(...), db: Session = Depends(get_db)):
    registered_user = db.query(UserORM).filter(UserORM.email == user.email).first()
    if registered_user is None:
        raise HTTPException(status_code=404, detail="User does not exist")

    if not verify_password(user.password, registered_user.password):
        raise HTTPException(status_code=401, detail="Password is incorrect")

    token = create_access_token(registered_user.email)
    return {"access_token": token, "token_type": "bearer"}
