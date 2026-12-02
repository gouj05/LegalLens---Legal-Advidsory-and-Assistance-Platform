
from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from authlib.integrations.starlette_client import OAuth
import secrets

from app.core.config import settings
from app.core.database import get_db
from app.models.user import User


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

templates = Jinja2Templates(directory="app/templates")

oauth = OAuth()

oauth.register(
    name="google",
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    server_metadata_url=(
        "https://accounts.google.com/"
        ".well-known/openid-configuration"
    ),
    client_kwargs={
        "scope": "openid email profile"
    }
)


@router.get("/login")
async def login(request: Request):
    redirect_uri = request.url_for("auth_callback")

    return await oauth.google.authorize_redirect(
        request,
        redirect_uri
    )


@router.get("/callback", name="auth_callback")
async def auth_callback(
    request: Request,
    db: Session = Depends(get_db)
):
    token = await oauth.google.authorize_access_token(request)

    user_info = token.get("userinfo")

    if not user_info:
        user_info = await oauth.google.parse_id_token(
            request,
            token
        )

    google_id = user_info["sub"]
    email = user_info["email"]
    name = user_info.get("name", "LegalLens User")

    user = db.query(User).filter(
        User.google_id == google_id
    ).first()

    is_new_user = user is None

    if is_new_user:
        user = User(
            google_id=google_id,
            name=name,
            email=email
        )

        db.add(user)
        db.commit()
        db.refresh(user)

    request.session.clear()
    request.session["user_id"] = user.id
    request.session["chat_session_id"] = secrets.token_urlsafe(32)

    if is_new_user:
        request.session["role_selection_required"] = True
        return RedirectResponse(
            url="/auth/role-selection",
            status_code=303
        )

    if not user.profile_completed:
        return RedirectResponse(
            url="/profile",
            status_code=303
        )

    return RedirectResponse(
        url="/dashboard",
        status_code=303
    )


@router.get("/role-selection")
async def role_selection_page(request: Request):
    if not request.session.get("user_id"):
        return RedirectResponse(url="/", status_code=303)

    if not request.session.get("role_selection_required"):
        return RedirectResponse(url="/dashboard", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="role_selection.html",
        context={}
    )


@router.post("/select-role")
async def select_role(
    request: Request,
    role: str = Form(...),
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")

    if not user_id:
        return RedirectResponse(url="/", status_code=303)

    # Only allow role selection during the new-user onboarding flow.
    if not request.session.get("role_selection_required"):
        return RedirectResponse(url="/dashboard", status_code=303)

    if role not in ["client", "consultant"]:
        return RedirectResponse(
            url="/auth/role-selection",
            status_code=303
        )

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        request.session.clear()
        return RedirectResponse(url="/", status_code=303)

    user.role = role
    db.commit()

    request.session.pop("role_selection_required", None)

    if not user.profile_completed:
        return RedirectResponse(url="/profile", status_code=303)

    return RedirectResponse(url="/dashboard", status_code=303)


@router.get("/logout")
async def logout(request: Request):
    request.session.clear()

    return RedirectResponse(url="/", status_code=303)
