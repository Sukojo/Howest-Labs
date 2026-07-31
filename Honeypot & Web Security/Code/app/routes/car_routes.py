# Import needed libraries
# ---------------------------------------------------------------------------------------------------------
from fastapi import APIRouter, Request, Depends, Form, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
# ---------------------------------------------------------------------------------------------------------
# Import local files
# ---------------------------------------------------------------------------------------------------------
from ..database import get_db
from ..models.cars import CarTable, CommentTable
from .auth_routes import templates  # Reuse the template config
from ..dependencies import get_current_user

# ---------------------------------------------------------------------------------------------------------
# Declare Fast api router
# ---------------------------------------------------------------------------------------------------------
router = APIRouter()


# ---------------------------------------------------------------------------------------------------------
# Cars main route
# ---------------------------------------------------------------------------------------------------------
@router.get("/cars")
async def list_cars(request: Request, db: Session = Depends(get_db), user=Depends(get_current_user)):
    cars = db.query(CarTable).all()
    return templates.TemplateResponse(
        request=request,
        name="cars.html",
        context={"cars": cars, "current_user": user}
    )


# ---------------------------------------------------------------------------------------------------------
# Post comment api
# ---------------------------------------------------------------------------------------------------------
@router.post("/comment/{car_id}")
async def post_comment(car_id: int, text: str = Form(..., max_length=500), db: Session = Depends(get_db),
                       user=Depends(get_current_user)):
    # Clean input
    text = text.strip()

    # Reject empty comments
    if not text:
        raise HTTPException(status_code=400, detail="Comment cannot be empty.")

    # Check if car exists
    car = db.query(CarTable).filter(CarTable.id == car_id).first()
    if not car:
        raise HTTPException(status_code=404, detail="Car not found.")

    # Create comment
    new_comment = CommentTable(text=text, car_id=car_id, user_id=user.id)
    db.add(new_comment)
    db.commit()

    return RedirectResponse(url="/cars", status_code=status.HTTP_303_SEE_OTHER)
# ---------------------------------------------------------------------------------------------------------