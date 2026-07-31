# Hashing libraries
#----------------------------------------------------------------------------------------
import bcrypt
import hashlib
import hmac
#----------------------------------------------------------------------------------------
# Cookie libraries
#----------------------------------------------------------------------------------------
import os
import time
from dotenv import load_dotenv
#----------------------------------------------------------------------------------------
# Load secret key for HMAC
#----------------------------------------------------------------------------------------
load_dotenv()
SECRET_KEY:str = os.getenv("APP_SECRET_KEY")
#----------------------------------------------------------------------------------------
# bin -> gen salt -> combine password + hash -> multiple time on algorithm -> to string
#---------------------------------------------------------------------------------------
def get_password_hash(password: str) -> str:
    pwd_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(pwd_bytes, salt)
    return hashed.decode('utf-8')
#----------------------------------------------------------------------------------------
# Password check -> takes same time no matter what -> against time based attacks
#----------------------------------------------------------------------------------------
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw( plain_password.encode('utf-8'),  hashed_password.encode('utf-8'))
#----------------------------------------------------------------------------------------
# Sign user cookie with user uuid + timestamp retun uuid.signature
#----------------------------------------------------------------------------------------
def sign_user_id(user_id: str) -> str:
    user_str = str(user_id)
    # Get current Unix timestamp (e.g., 171256b822)i
    timestamp = str(int(time.time()))
    payload = f"{user_str}:{timestamp}"
    signature = hmac.new(
        SECRET_KEY.encode(),
        payload.encode(),
        hashlib.sha256).hexdigest()
    return f"{payload}.{signature}"
#----------------------------------------------------------------------------------------
# Check user cookie by comparing signatuires
#----------------------------------------------------------------------------------------
def get_id_from_signed_cookie(signed_value: str) -> str | None: 
    try:
        payload, signature = signed_value.split(".")
        user_id_str, timestamp_str = payload.split(":")
        # 1. Verify the signature
        expected_sig = hmac.new(
            SECRET_KEY.encode(),
            payload.encode(),
            hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected_sig):
            return None 
        # Check 2h time limit
        age_limit = 7200 
        if int(time.time()) - int(timestamp_str) > age_limit:
            return None 
        return user_id_str 
    except:
        return None
#----------------------------------------------------------------------------------------




