from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.models.user import User

from app.schemas.user import (
    UserProfileUpdate,
    UserResponse
)

from app.dependencies.auth import get_current_user


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


# Get current logged-in user
@router.get(
    "/me",
    response_model=UserResponse
)
def get_my_profile(
    current_user: User = Depends(
        get_current_user
    )
):

    return current_user


# Update profile
@router.put(
    "/profile",
    response_model=UserResponse
)
def update_profile(
    profile_data: UserProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    current_user.phone = profile_data.phone

    current_user.city = profile_data.city

    current_user.state = profile_data.state

    current_user.profile_completed = True


    db.commit()

    db.refresh(current_user)


    return current_user

# Temporary testing endpoint
@router.get(
    "/test",
    response_model=list[UserResponse]
)
def get_users(
    db: Session = Depends(get_db)
):

    users = db.query(User).all()

    return users