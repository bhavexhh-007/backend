"""
Auth router — handles login for Admin, Student, and Parent.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
import models
import schemas
import auth

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=schemas.TokenResponse)
def login(payload: schemas.LoginRequest, db: Session = Depends(get_db)):

    user = db.query(models.User).filter(
        models.User.email == payload.email,
        models.User.role == payload.role
    ).first()

    if not user or not auth.verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email, password, or role."
        )

    access_token = auth.create_access_token(data={"sub": str(user.id), "role": user.role})

    return schemas.TokenResponse(
        access_token=access_token,
        role=user.role,
        name=user.name,
        user_id=user.id
    )
