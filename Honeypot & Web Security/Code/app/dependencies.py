# Import External libraries
#--------------------------------------------------------------------------------
from fastapi import Request, HTTPException, Depends, status
from sqlalchemy.orm import Session
#--------------------------------------------------------------------------------
# Import local files
#--------------------------------------------------------------------------------
from .database import get_db
from .models.user import UserTable
from .auth import get_id_from_signed_cookie
#--------------------------------------------------------------------------------
# Get user if exists
#--------------------------------------------------------------------------------
async def get_current_user(request: Request, db: Session = Depends(get_db)):
    signed_cookie = request.cookies.get("session_user")
    # 1. Handle missing cookie (expired or not logged in)
    if not signed_cookie:
        # 307 Redirect keeps the user flow smooth
        raise HTTPException(
            status_code=307, 
            headers={"Location": "/login"})
    # 2. Decode the cookie
    user_id = get_id_from_signed_cookie(signed_cookie)
    # Check if the signature was valid
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid session")
    # 3. Fetch user and check status
    user = db.query(UserTable).filter(UserTable.id == user_id).first()
    # BLOCK DISABLED USERS (The "Admin Kill-Switch")
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    if not user.is_active:
        # 403 is correct here because they are authenticated, but forbidden
        raise HTTPException(status_code=403, detail="Account disabled by administrator")
    return user
#--------------------------------------------------------------------------------
# Get user if admin role
#--------------------------------------------------------------------------------
async def get_current_admin(current_user: UserTable = Depends(get_current_user)):
    if not current_user or current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Access denied: Admins only")
    return current_user
#--------------------------------------------------------------------------------



