
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.consultant import Consultant
from app.models.user import User


router = APIRouter(
    prefix="/consultants",
    tags=["Legal Consultants"]
)


# ---------- Authentication and role checks ----------

def get_logged_in_consultant(request, db: Session) -> User:
    user_id = request.session.get("user_id")

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Please log in first."
        )

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User account not found."
        )

    if user.role != "consultant":
        raise HTTPException(
            status_code=403,
            detail="Only consultant accounts can manage consultant profiles."
        )

    return user


# ---------- Request schema ----------

class ConsultantProfileInput(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    specialization: str = Field(min_length=2, max_length=150)
    experience_years: int = Field(default=0, ge=0, le=80)
    qualification: str | None = Field(default=None, max_length=200)
    bio: str | None = Field(default=None, max_length=3000)
    city: str | None = Field(default=None, max_length=100)
    phone: str | None = Field(default=None, max_length=20)
    is_available: bool = True


# ---------- Helpers ----------

def profile_to_dict(profile: Consultant):
    return {
        "id": profile.id,
        "user_id": profile.user_id,
        "name": profile.name,
        "specialization": profile.specialization,
        "experience_years": profile.experience_years,
        "qualification": profile.qualification,
        "bio": profile.bio,
        "city": profile.city,
        "email": profile.email,
        "phone": profile.phone,
        "is_available": profile.is_available,
    }


# ---------- Consultant's own profile ----------

@router.get("/me")
def get_my_profile(
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_logged_in_consultant(request, db)

    profile = db.query(Consultant).filter(
        Consultant.user_id == user.id
    ).first()

    if not profile:
        return {
            "profile_exists": False,
            "message": "Please create your consultant profile."
        }

    return {
        "profile_exists": True,
        "profile": profile_to_dict(profile)
    }


@router.post("/me", status_code=201)
def create_my_profile(
    data: ConsultantProfileInput,
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_logged_in_consultant(request, db)

    existing_profile = db.query(Consultant).filter(
        Consultant.user_id == user.id
    ).first()

    if existing_profile:
        raise HTTPException(
            status_code=409,
            detail="You already have a consultant profile. Use PUT /consultants/me to update it."
        )

    profile = Consultant(
        user_id=user.id,
        name=data.name.strip(),
        specialization=data.specialization.strip(),
        experience_years=data.experience_years,
        qualification=data.qualification,
        bio=data.bio,
        city=data.city,
        email=user.email,
        phone=data.phone,
        is_available=data.is_available,
    )

    db.add(profile)

    try:
        db.commit()
        db.refresh(profile)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save consultant profile."
        )

    return profile_to_dict(profile)


@router.put("/me")
def update_my_profile(
    data: ConsultantProfileInput,
    request: Request,
    db: Session = Depends(get_db)
):
    user = get_logged_in_consultant(request, db)

    profile = db.query(Consultant).filter(
        Consultant.user_id == user.id
    ).first()

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Create your consultant profile first."
        )

    profile.name = data.name.strip()
    profile.specialization = data.specialization.strip()
    profile.experience_years = data.experience_years
    profile.qualification = data.qualification
    profile.bio = data.bio
    profile.city = data.city
    profile.phone = data.phone
    profile.is_available = data.is_available

    db.commit()
    db.refresh(profile)

    return profile_to_dict(profile)


# ---------- Public consultant directory ----------

@router.get("/")
def list_consultants(
    specialization: str | None = None,
    city: str | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Consultant).filter(
        Consultant.is_available.is_(True)
    )

    if specialization and specialization.strip():
        query = query.filter(
            Consultant.specialization.ilike(
                f"%{specialization.strip()}%"
            )
        )

    if city and city.strip():
        query = query.filter(
            Consultant.city.ilike(f"%{city.strip()}%")
        )

    consultants = query.order_by(Consultant.name.asc()).all()

    return [
        profile_to_dict(consultant)
        for consultant in consultants
    ]


@router.get("/{consultant_id}")
def get_consultant(
    consultant_id: int,
    db: Session = Depends(get_db)
):
    consultant = db.query(Consultant).filter(
        Consultant.id == consultant_id,
        Consultant.is_available.is_(True)
    ).first()

    if consultant is None:
        raise HTTPException(
            status_code=404,
            detail="Consultant not found or unavailable."
        )

    return profile_to_dict(consultant)
