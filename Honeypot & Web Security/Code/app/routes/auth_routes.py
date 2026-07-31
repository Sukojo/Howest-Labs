# Path and FastApi libraries 
#--------------------------------------------------------------------------------------------------------------
import re
import asyncio
from fastapi import APIRouter, Form, Request, Depends, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from pathlib import Path
#--------------------------------------------------------------------------------------------------------------
# Relative local imports
#--------------------------------------------------------------------------------------------------------------
from ..database import get_db
from ..models.user import UserTable
from ..auth import get_password_hash, verify_password, sign_user_id
#--------------------------------------------------------------------------------------------------------------
# Define as router
#--------------------------------------------------------------------------------------------------------------
router = APIRouter()
#--------------------------------------------------------------------------------------------------------------
# Setup Templates path relative to THIS file
#--------------------------------------------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
#--------------------------------------------------------------------------------------------------------------
# Validation helpers
#--------------------------------------------------------------------------------------------------------------
USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,32}$")
PASSWORD_MIN_LENGTH = 12

def validate_username(username: str) -> str | None:
    username = username.strip()

    if not USERNAME_RE.fullmatch(username):
        return "Username must be 3-32 characters long and only contain letters, numbers, dots, underscores, or hyphens."
    return None

def validate_password_strength(password: str) -> str | None:
    if len(password) < PASSWORD_MIN_LENGTH:
        return f"Password must be at least {PASSWORD_MIN_LENGTH} characters long."
    if not re.search(r"[a-z]", password):
        return "Password must contain at least one lowercase letter."
    if not re.search(r"[A-Z]", password):
        return "Password must contain at least one uppercase letter."
    if not re.search(r"\d", password):
        return "Password must contain at least one number."
    if not re.search(r"[^A-Za-z0-9]", password):
        return "Password must contain at least one special character."
    return None
#--------------------------------------------------------------------------------------------------------------
# GET routes
#--------------------------------------------------------------------------------------------------------------
@router.get("/login", response_class=HTMLResponse)
async def get_login(request: Request):
    return templates.TemplateResponse(request, "login.html")

#--------------------------------------------------------------------------------------------------------------
@router.get("/register", response_class=HTMLResponse)
async def get_register(request: Request):
    return templates.TemplateResponse(request, "register.html")
#--------------------------------------------------------------------------------------------------------------
# POST routes
#--------------------------------------------------------------------------------------------------------------
@router.post("/register")
async def post_register(
    request: Request,
    username: str = Form(..., max_length=50),
    password: str = Form(..., max_length=100),
    db: Session = Depends(get_db)):

    if request.cookies.get("session_user"):
        return RedirectResponse(url="/cars", status_code=status.HTTP_303_SEE_OTHER)

    username = username.strip()

    username_error = validate_username(username)
    if username_error:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": username_error},
            status_code=400
        )

    password_error = validate_password_strength(password)
    if password_error:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": password_error},
            status_code=400
        )

    existing_user = db.query(UserTable).filter(UserTable.username.ilike(username)).first()
    if existing_user:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Invalid username or password."},
            status_code=409
        )

    hashed_pwd = get_password_hash(password)
    new_user = UserTable(username=username, password=hashed_pwd, role="user")
    db.add(new_user)
    db.commit()

    return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
#--------------------------------------------------------------------------------------------------------------
@router.post("/login")
async def post_login(
    request: Request,
    username: str = Form(..., max_length=50),
    password: str = Form(..., max_length=100),
    db: Session = Depends(get_db)):

    username = username.strip()
    user = db.query(UserTable).filter(UserTable.username.ilike(username)).first()

    login_ok = False

    if user and user.is_active and verify_password(password, user.password):
        login_ok = True

    if login_ok:
        redirect = RedirectResponse(url="/cars", status_code=status.HTTP_303_SEE_OTHER)
        secure_value = sign_user_id(user.id)
        redirect.set_cookie(
            key="session_user",
            value=secure_value,
            httponly=True,
            max_age=3600,
            samesite="strict",
            secure=True
        )
        return redirect

    await asyncio.sleep(2)

    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": "Invalid username or password."},
        status_code=401
    )
#--------------------------------------------------------------------------------------------------------------