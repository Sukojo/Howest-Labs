# Import needed libraries
# ------------------------------------------------------------------------------------
import os
import io
import re
import time
from pathlib import Path
from PIL import Image, UnidentifiedImageError
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
# ------------------------------------------------------------------------------------
# Import local files
# ------------------------------------------------------------------------------------
from ..database import get_db
from ..models.user import UserTable
from ..dependencies import get_current_user
from ..auth import verify_password, get_password_hash

# ------------------------------------------------------------------------------------
# Declare Router & Paths
# ------------------------------------------------------------------------------------
router = APIRouter()
BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "static" / "avatars"
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
# ------------------------------------------------------------------------------------
# Security Settings
# ------------------------------------------------------------------------------------
MAX_FILE_SIZE = 2 * 1024 * 1024  # 2MB limit
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,32}$")
PASSWORD_MIN_LENGTH = 12


# ------------------------------------------------------------------------------------
# Validation Helpers
# ------------------------------------------------------------------------------------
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


# ------------------------------------------------------------------------------------
# GET request for the Profile Page
# ------------------------------------------------------------------------------------
@router.get("/profile")
async def get_profile(request: Request, user: UserTable = Depends(get_current_user)):
    return templates.TemplateResponse(request, "profile.html", {"current_user": user})


# ------------------------------------------------------------------------------------
# POST request for profile picture update (With RCE/Polyglot Protection)
# ------------------------------------------------------------------------------------
@router.post("/profile/update")
async def update_profile(
        avatar: UploadFile = File(None),
        db: Session = Depends(get_db),
        user: UserTable = Depends(get_current_user)):
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    if avatar and avatar.filename:
        ext = os.path.splitext(avatar.filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(status_code=400, detail="Forbidden file type.")
        content = await avatar.read()
        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File too large (Max 2MB).")
        try:
            img_stream = io.BytesIO(content)
            img = Image.open(img_stream)
            img.verify()
            img = Image.open(io.BytesIO(content))

            unique_name = f"{user.id}.png"
            file_path = UPLOAD_DIR / unique_name
            img.convert("RGB").save(file_path, "PNG", optimize=True)
            # Timestamp cache-buster so browser updates image immediately
            cache_buster = int(time.time())
            user.avatar_url = f"/static/avatars/{unique_name}?v={cache_buster}"
        except (UnidentifiedImageError, ValueError, OSError):
            raise HTTPException(status_code=400, detail="Malicious or corrupt image detected.")
    db.commit()
    return RedirectResponse(url="/profile", status_code=303)


# ------------------------------------------------------------------------------------
# POST request for changing Username
# ------------------------------------------------------------------------------------
@router.post("/profile/username")
async def update_username(
        request: Request,
        new_username: str = Form(..., max_length=32),
        db: Session = Depends(get_db),
        user: UserTable = Depends(get_current_user)):
    new_username = new_username.strip()

    username_error = validate_username(new_username)
    if username_error:
        return templates.TemplateResponse(
            request,
            "profile.html",
            {"current_user": user, "error": username_error},
            status_code=400
        )

    existing_user = db.query(UserTable).filter(UserTable.username.ilike(new_username)).first()
    if existing_user and existing_user.id != user.id:
        return templates.TemplateResponse(
            request,
            "profile.html",
            {"current_user": user, "error": "Username is already taken."},
            status_code=409
        )

    user.username = new_username
    db.commit()
    return templates.TemplateResponse(
        request,
        "profile.html",
        {"current_user": user, "success": "Username updated successfully!"})


# ------------------------------------------------------------------------------------
# POST request for changing Password
# ------------------------------------------------------------------------------------
@router.post("/profile/password")
async def update_password(
        request: Request,
        current_password: str = Form(..., max_length=100),
        new_password: str = Form(..., max_length=100),
        confirm_password: str = Form(..., max_length=100),
        db: Session = Depends(get_db),
        user: UserTable = Depends(get_current_user)):
    if not verify_password(current_password, user.password):
        return templates.TemplateResponse(
            request,
            "profile.html",
            {"current_user": user, "error": "Incorrect current password."},
            status_code=400
        )

    if new_password != confirm_password:
        return templates.TemplateResponse(
            request,
            "profile.html",
            {"current_user": user, "error": "New passwords do not match."},
            status_code=400
        )

    if verify_password(new_password, user.password):
        return templates.TemplateResponse(
            request,
            "profile.html",
            {"current_user": user, "error": "New password must be different from the current password."},
            status_code=400
        )

    password_error = validate_password_strength(new_password)
    if password_error:
        return templates.TemplateResponse(
            request,
            "profile.html",
            {"current_user": user, "error": password_error},
            status_code=400
        )

    user.password = get_password_hash(new_password)
    db.commit()

    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(key="session_user", httponly=True, samesite="strict")
    return response


# ------------------------------------------------------------------------------------
# GET LOGOUT
# ------------------------------------------------------------------------------------
@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(key="session_user", httponly=True, samesite="strict")
    return response