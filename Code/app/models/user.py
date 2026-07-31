# Import needed libraries
#------------------------------------------------------------------------------------
from sqlalchemy import String, DateTime, func, Boolean, Column
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
import uuid
#------------------------------------------------------------------------------------
# Import Base for table declaration
#------------------------------------------------------------------------------------
from ..database import Base # Import Base from your database setup
#------------------------------------------------------------------------------------
# Define users table
#------------------------------------------------------------------------------------
class UserTable(Base):
    __tablename__ = "users"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    username: Mapped[str] = mapped_column(String, unique=True)
    password: Mapped[str] = mapped_column(String)
    role: Mapped[str] = mapped_column(String, default="user")
    avatar_url = Column(String, default="/static/avatars/default.jpg")
    is_active = Column(Boolean, default=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=func.now())
#------------------------------------------------------------------------------------


