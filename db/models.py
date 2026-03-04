import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import BigInteger, String, Float, ForeignKey, DateTime, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship, DeclarativeBase

class Base(DeclarativeBase):
    pass

class Receipt(Base):
    __tablename__ = "receipts"
    
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    
    items: Mapped[list["Item"]] = relationship(
        "Item", back_populates="receipt", cascade="all, delete-orphan"
    )

class Item(Base):
    __tablename__ = "items"
    
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    receipt_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("receipts.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(255))
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    quantity: Mapped[float] = mapped_column(Float, default=1.0)
    category: Mapped[str] = mapped_column(String(100))
    
    receipt: Mapped["Receipt"] = relationship("Receipt", back_populates="items")
