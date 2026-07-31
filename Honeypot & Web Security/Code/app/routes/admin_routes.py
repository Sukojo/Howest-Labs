# External libraries
#---------------------------------------------------------------------------------------------------------
from fastapi import APIRouter, Request, Depends, HTTPException, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from pathlib import Path
#---------------------------------------------------------------------------------------------------------
# Local Imports
#---------------------------------------------------------------------------------------------------------
from ..database import get_db
from ..models.user import UserTable
from ..dependencies import get_current_admin # THE SECURITY LOCK
#---------------------------------------------------------------------------------------------------------
# API router
#---------------------------------------------------------------------------------------------------------
router = APIRouter(prefix="/admin")
#---------------------------------------------------------------------------------------------------------
# Template setup
#---------------------------------------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
#---------------------------------------------------------------------------------------------------------
# GET see users (The Dashboard)
#---------------------------------------------------------------------------------------------------------
@router.get("/dashboard", response_class=HTMLResponse)
async def admin_dashboard(
    request: Request, 
    db: Session = Depends(get_db),
    admin: UserTable = Depends(get_current_admin)): # Security lock
    users = db.query(UserTable).all()
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={"users": users, "current_user": admin })
#---------------------------------------------------------------------------------------------------------
# POST DELETE USER
#---------------------------------------------------------------------------------------------------------
@router.post("/delete/{user_id}")
async def delete_user(
    user_id: str, 
    db: Session = Depends(get_db),
    admin: UserTable = Depends(get_current_admin)): # Security lock
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Suicide not allowed: Cannot delete yourself.")
    user = db.query(UserTable).filter(UserTable.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return RedirectResponse(url="/admin/dashboard", status_code=303)
#---------------------------------------------------------------------------------------------------------
# POST CHANGE ROLE (promote/demote)
#---------------------------------------------------------------------------------------------------------
@router.post("/toggle-role/{user_id}")
async def toggle_role(
    user_id: str, 
    db: Session = Depends(get_db),
    admin: UserTable = Depends(get_current_admin)): # Security lock
    if user_id == admin.id:
         raise HTTPException(status_code=400, detail="Cannot change your own role.")
    user = db.query(UserTable).filter(UserTable.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.role = "admin" if user.role == "user" else "user"
    db.commit()
    return RedirectResponse(url="/admin/dashboard", status_code=303)
#---------------------------------------------------------------------------------------------------------
# Toggle user status active/inactive
#---------------------------------------------------------------------------------------------------------
@router.post("/toggle-status/{user_id}")
async def toggle_status(
    user_id: str, 
    db: Session = Depends(get_db), 
    admin: UserTable = Depends(get_current_admin)):
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="Cannot disable your own account.")

    user = db.query(UserTable).filter(UserTable.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = not user.is_active
    db.commit()
    return RedirectResponse(url="/admin/dashboard", status_code=303)
#---------------------------------------------------------------------------------------------------------














