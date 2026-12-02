from fastapi import Request, HTTPException, Depends

from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.user import User


def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
):

    user_id = request.session.get("user_id")

    if not user_id:

        raise HTTPException(
            status_code=401,
            detail="Not authenticated"
        )


    user = db.query(User).filter(
        User.id == user_id
    ).first()


    if not user:

        raise HTTPException(
            status_code=401,
            detail="User not found"
        )


    return user