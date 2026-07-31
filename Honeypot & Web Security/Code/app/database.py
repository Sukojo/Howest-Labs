# Needed for relative path handling
#----------------------------------------------------------------------------------
import os
#----------------------------------------------------------------------------------
# ORM libraries
#----------------------------------------------------------------------------------
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
#----------------------------------------------------------------------------------
# Database location settings
#----------------------------------------------------------------------------------
current_dir = os.path.dirname(os.path.realpath(__file__)) 
DATABASE_URL = f"sqlite:///{os.path.join(current_dir, '../honeypot.db')}"
#----------------------------------------------------------------------------------
# Connection to SQLite database for multi threaded FastApi interaction
#----------------------------------------------------------------------------------
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
#----------------------------------------------------------------------------------
# Create a SQLite session
#----------------------------------------------------------------------------------
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
#----------------------------------------------------------------------------------
#  Table tag
#----------------------------------------------------------------------------------
class Base(DeclarativeBase):
    pass
#----------------------------------------------------------------------------------
# Safe database handling
#----------------------------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
#----------------------------------------------------------------------------------


