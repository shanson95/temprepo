import enum
from decimal import Decimal
from typing import Optional
from sqlalchemy import Integer, LargeBinary, Numeric, String, ForeignKey, Enum, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.extensions import db

class ExpenseCategory(enum.Enum):
    meal = "Meal"
    travel = "Travel"
    entertainment = "Entertainment"
    supplies_incidentals = "Supplies & Incidentals"
    mileage = "Mileage"

class Expense(db.Model):
    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[ExpenseCategory] = mapped_column(Enum(ExpenseCategory), nullable=False)
    # use Numeric so tests see Decimal("12.34"), not float
    amount: Mapped["Decimal"] = mapped_column(Numeric(10, 2), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    
    trip_id: Mapped[Optional[int]] = mapped_column(
    ForeignKey("trips.id"),
    nullable=True,
    )
    # relationships
    trip = relationship("Trip", back_populates="expenses")
    images = relationship("ExpenseImage", back_populates="expense", cascade="all, delete-orphan")

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

class ExpenseImage(db.Model):
    __tablename__ = "expense_images"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    expense_id: Mapped[int] = mapped_column(ForeignKey("expenses.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(50), nullable=False)
    data = mapped_column(LargeBinary, nullable=False)

    expense = relationship("Expense", back_populates="images")

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)
