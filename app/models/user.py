#THIS IS : app/models/user.py
from sqlalchemy import Column, Integer, String, Enum
from sqlalchemy.orm import relationship

from app.database import Base
import enum

class Role(enum.Enum):
    admin = "admin"
    manager = "manager"
    user = "user"
 
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(100), unique=True, index=True)
    hashed_password = Column(String(100))
    role = Column(Enum(Role), default=Role.user)
    invoices = relationship("Invoice", back_populates="user")   
    files = relationship("UploadedFile", back_populates="owner")





