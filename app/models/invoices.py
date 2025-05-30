from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Enum,Float
from sqlalchemy.orm import relationship
from app.database import Base, engine
import enum
from datetime import datetime
from pydantic import BaseModel
from datetime import date
from typing import Optional

Base.metadata.create_all(bind=engine)

# schemas
class InvoiceStatus(enum.Enum):
    draft = "draft"
    sent = "sent"
    paid = "paid"

# # schemas
# class UploadedFileSchema(BaseModel):
#     id: int
#     filename: str
#     filepath: str
#     upload_time: datetime

#     class Config:
#         orm_mode = True

from pydantic import BaseModel

class UploadedFileSchema(BaseModel):
    filename: str
    upload_time: datetime
    filepath: str
    owner_id: int

    class Config:
        from_attributes = True  # ✅ Corrected version for FastAPI V2


# class Invoice(Base):
#     __tablename__ = "invoices"

#     id = Column(Integer, primary_key=True, index=True)
#     client_email = Column(String(255), index=True)
#     client_name =  Column(String(255), index=True)
#     contract_text =  Column(String(255), index=True)
#     amount = Column(Integer)
#     status = Column(Enum(InvoiceStatus), default=InvoiceStatus.draft)
#     created_at = Column(DateTime, default=datetime.utcnow)
#     user_id = Column(Integer, ForeignKey("users.id"))
#     user = relationship("User", back_populates="invoices")


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)  # ✅ Add this
    client_email = Column(String(255), index=True)
    client_name = Column(String(255), index=True)
    contract_text = Column(String(255), index=True)
    amount = Column(Float, nullable=True)
    due_date = Column(DateTime)  # ✅ Add this
    status = Column(Enum(InvoiceStatus), default=InvoiceStatus.draft)
    created_at = Column(DateTime, default=datetime.utcnow)
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="invoices")
    items = relationship("InvoiceItem", back_populates="invoice", cascade="all, delete-orphan")



class InvoiceItem(Base):
    __tablename__ = "invoice_items"

    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id"))
    description = Column(String(255), nullable=False)
    quantity = Column(Integer, default=1)
    unit_price = Column(Float, nullable=False)

    invoice = relationship("Invoice", back_populates="items")

# class Item(Base):
#     __tablename__ = "items"

#     id = Column(Integer, primary_key=True)
#     invoice_id = Column(Integer, ForeignKey("invoices.id"))
#     description = Column(String(255))
#     quantity = Column(Integer)
#     unit_price = Column(Float)

#     invoice = relationship("Invoice", back_populates="items")




class InvoiceCreate(BaseModel):
    title: str
    description: Optional[str] = None
    amount: float
    due_date: date


class SignedFile(Base):
    __tablename__ = "signed_files"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    timestamp = Column(DateTime, default=datetime.utcnow)


class UploadedFileSchema(BaseModel):
    filename: str
    filepath: str
    upload_time: datetime
    owner_id: int

    class Config:
        from_attributes = True  # ✅ Corrected version for FastAPI V2


class UploadedFile(Base):
    __tablename__ = "uploaded_files"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    filepath = Column(String(255), nullable=False)
    upload_time = Column(DateTime, default=datetime.utcnow)
    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="files")

