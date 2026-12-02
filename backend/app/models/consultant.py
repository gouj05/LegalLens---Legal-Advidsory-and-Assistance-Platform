from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
)
from sqlalchemy.sql import func

from app.core.database import Base


class Consultant(Base):
    __tablename__ = "consultants"

    id = Column(Integer, primary_key=True, index=True)

    # Link the consultant profile to a Google-authenticated user.
    # Nullable initially so existing sample records remain valid.
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=True,
        index=True,
    )

    name = Column(String(150), nullable=False)
    specialization = Column(String(150), nullable=False)
    experience_years = Column(Integer, nullable=False, default=0)
    qualification = Column(String(200), nullable=True)
    bio = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    is_available = Column(Boolean, nullable=False, default=True)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        )
