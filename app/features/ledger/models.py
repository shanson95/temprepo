from datetime import datetime
from sqlalchemy import Integer, Float, ForeignKey, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.extensions import db

class LineItem(db.Model):
    __tablename__ = "line_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    payee_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    amount: Mapped[float] = mapped_column(Float, nullable=False)
    issued_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    check_number: Mapped[str] = mapped_column(String(50), nullable=True)

    # Relationships
    payee = relationship("User", back_populates="line_items")

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)
