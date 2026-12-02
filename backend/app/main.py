
from fastapi import FastAPI, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy.orm import Session

from app.routers import consultants, chat, users, auth
from app.core.config import settings
from app.core.database import get_db
from app.models.user import User


app = FastAPI(
    title="LegalLens",
    description="Smart Legal Advisory and Consultation Platform",
    version="1.0.0"
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.SECRET_KEY
)

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

templates = Jinja2Templates(directory="app/templates")


# Routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(chat.router)
app.include_router(consultants.router)


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/profile")
def profile_page(request: Request):
    if not request.session.get("user_id"):
        return RedirectResponse(url="/", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="profile.html",
        context={}
    )


@app.get("/dashboard")
def dashboard_page(
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")

    if not user_id:
        return RedirectResponse(url="/", status_code=303)

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        request.session.clear()
        return RedirectResponse(url="/", status_code=303)

    if not user.profile_completed:
        return RedirectResponse(url="/profile", status_code=303)

    if user.role == "consultant":
        return RedirectResponse(
            url="/consultant-dashboard",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"user": user}
    )


@app.get("/consultant-dashboard")
def consultant_dashboard_page(
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")

    if not user_id:
        return RedirectResponse(url="/", status_code=303)

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        request.session.clear()
        return RedirectResponse(url="/", status_code=303)

    if not user.profile_completed:
        return RedirectResponse(url="/profile", status_code=303)

    if user.role != "consultant":
        return RedirectResponse(url="/dashboard", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="consultant_dashboard.html",
        context={"user": user}
    )
@app.get("/consultants-page")
def consultants_page(
    request: Request,
    db: Session = Depends(get_db)
):
    user_id = request.session.get("user_id")

    if not user_id:
        return RedirectResponse(url="/", status_code=303)

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        request.session.clear()
        return RedirectResponse(url="/", status_code=303)

    if not user.profile_completed:
        return RedirectResponse(url="/profile", status_code=303)

    if user.role != "client":
        return RedirectResponse(
            url="/consultant-dashboard",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="consultants.html",
        context={"user": user}
    )