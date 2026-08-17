from fastapi import APIRouter, Body, Depends
from sqlalchemy.orm import Session

from auth.models import UserLoginSchema, UserSignupSchema
from auth.utils import create_access_token, hash_password, verify_password
from database import UserORM, get_db


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", tags=["Auth"])
async def login(user: UserLoginSchema = Body(...), db: Session = Depends(get_db)):
    registered = db.query(UserORM).filter(UserORM.email == user.email).first()

    if registered is None:
        return {"error": "user does not exist."}

    if verify_password(user.password, registered.password):
        token = create_access_token(registered.email)
        return {"id": registered.id, "email": registered.email, "access_token": token}

    return {"error": "password is incorrect."}


@router.post("/signup", tags=["Auth"])
async def signup(user: UserSignupSchema = Body(...), db: Session = Depends(get_db)):
    already_exists = db.query(UserORM).filter(UserORM.email == user.email).first()

    if already_exists:
        return {"error": "User already exists"}

    if user.password != user.password_confirmation:
        return {"error": "Passwords are different"}

    hashed = hash_password(user.password)
    new_user = UserORM(email=user.email, password=hashed)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = create_access_token(new_user.email)
    return {"id": new_user.id, "email": new_user.email, "access_token": token}
