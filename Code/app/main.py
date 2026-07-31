# Import FastApi libraries
# ----------------------------------------------------------------
from fastapi import Depends, FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
import os
from dotenv import load_dotenv
# ----------------------------------------------------------------
# Import local libraries for databse and route handling
# ----------------------------------------------------------------
from .database import engine, Base
from .routes.auth_routes import router as auth_router
from .routes.admin_routes import router as admin_router
from .routes.car_routes import router as car_router
from .dependencies import get_current_admin, get_current_user
from .routes.user_routes import router as user_router
from .routes.honeypot_routes import router as honeypot_router
# ----------------------------------------------------------------
# Initialize the Database -> create if not created
# ----------------------------------------------------------------
Base.metadata.create_all(bind=engine)
# ----------------------------------------------------------------
# Initialize FastApi for web using the desired debug mode 
# ----------------------------------------------------------------
load_dotenv()
DEBUG_MODE = os.getenv("DEBUG", "false").lower() == "true"
app = FastAPI(debug=DEBUG_MODE)
# ----------------------------------------------------------------
# Include the routes
# ----------------------------------------------------------------
app.include_router(auth_router)
app.include_router(honeypot_router)
app.include_router(admin_router, dependencies=[Depends(get_current_admin)])
app.include_router(car_router, dependencies=[Depends(get_current_user)])
app.include_router(user_router, dependencies=[Depends(get_current_user)])
# ----------------------------------------------------------------
# Declare static path for images
# ----------------------------------------------------------------
app.mount("/static", StaticFiles(directory="static"), name="static")
# ----------------------------------------------------------------
# Declare roote folder
# ----------------------------------------------------------------
@app.get("/")
async def root():
    return RedirectResponse(url="/login", status_code=303)
# ----------------------------------------------------------------

