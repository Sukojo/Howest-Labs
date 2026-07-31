# Import external libraries
#------------------------------------------------------------------------------------
import time
import json
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime, timezone
from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
#------------------------------------------------------------------------------------
# Import local files
#------------------------------------------------------------------------------------
# Declare router
#------------------------------------------------------------------------------------
router = APIRouter()
#------------------------------------------------------------------------------------
# Ninja template declaration for honeypot page
#------------------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
#------------------------------------------------------------------------------------
# Logging Setup for Elasticsearch (JSON Lines)
#------------------------------------------------------------------------------------
HONEYPOT_LOG_FILE = BASE_DIR / "honeypot.jsonl"
# Create a dedicated logger for the honeypot
security_logger = logging.getLogger("honeypot_logger")
security_logger.setLevel(logging.INFO)
# Prevent disk-fill DoS: Keep max 3 backups of 5MB each
file_handler = RotatingFileHandler(
    HONEYPOT_LOG_FILE, 
    maxBytes=5 * 1024 * 1024, # 5 MB limit
    backupCount=3
)
security_logger.addHandler(file_handler)
#------------------------------------------------------------------------------------
# THE TRAP: Fake Admin Login Page
#------------------------------------------------------------------------------------
@router.get("/admin")
async def fake_admin_login_redirect():
    # Pass the URL directly, no request object needed here
    return RedirectResponse(url="/admin/login", status_code=303)

@router.get("/admin/login")
async def fake_admin_login(request: Request):
    return templates.TemplateResponse(request, "fake_admin.html")
#------------------------------------------------------------------------------------
# THE SNARE: Catch credentials and log them securely to JSON file
#------------------------------------------------------------------------------------
@router.post("/admin/login")
async def catch_hacker(
    request: Request,
    username: str = Form(None),
    password: str = Form(None)):
    # 1. Gather and TRUNCATE attacker data to prevent memory crashes
    client_ip = request.client.host
    user_agent = request.headers.get("user-agent", "Unknown")[:500] 
    # Safely truncate username and password if they exist
    safe_username = username[:255] if username else "None"
    safe_password = password[:255] if password else "None"
    # 2. Build the JSON object for Elasticsearch
    log_data = {
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "ip_address": client_ip,
        "user_agent": user_agent,
        "attempted_username": safe_username,
        "attempted_password": safe_password,
        "event_type": "honeypot_auth_failure"
    }
    # 3. Write directly to the .jsonl file
    security_logger.info(json.dumps(log_data))
    # 4. The Tarpit: Sleep for 3 seconds to throttle brute-force attacks
    time.sleep(3)
    # 5. Return fake error to string them along
    return templates.TemplateResponse(
        request, 
        "fake_admin.html", 
        {"error": "Invalid administrative credentials. Attempt logged."} )
#------------------------------------------------------------------------------------


