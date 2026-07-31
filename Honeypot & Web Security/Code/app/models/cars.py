# Import required libraries
#-------------------------------------------------------------------------------------
from sqlalchemy import Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
import datetime
#-------------------------------------------------------------------------------------
# Import local files
#-------------------------------------------------------------------------------------
from ..database import Base 
#-------------------------------------------------------------------------------------
# Declare car table data schema
#-------------------------------------------------------------------------------------
class CarTable(Base):
    __tablename__ = "cars"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    description: Mapped[str] = mapped_column(String)
    image_url: Mapped[str] = mapped_column(String)
    comments = relationship("CommentTable", back_populates="car")
#-------------------------------------------------------------------------------------
# Decaler comment data schema
#-------------------------------------------------------------------------------------
class CommentTable(Base):
    __tablename__ = "comments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    text: Mapped[str] = mapped_column(String)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"))
    car_id: Mapped[int] = mapped_column(ForeignKey("cars.id"))
    timestamp: Mapped[datetime.datetime] = mapped_column(DateTime, default=func.now())

    car = relationship("CarTable", back_populates="comments")
    # If UserTable is in a different file, you might need to import it or use a string
    user = relationship("UserTable")
#-------------------------------------------------------------------------------------


