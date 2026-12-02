from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


class UserProfileUpdate(BaseModel):
    phone: str
    city: str
    state: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    phone: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None

    profile_completed: bool
    created_at: datetime

    class Config:
        from_attributes = True