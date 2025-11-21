import enum
from datetime import datetime
from sqlalchemy import Integer, ForeignKey, DateTime, String, Text, Enum, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.extensions import db
from typing import Optional

class TripStatus(enum.Enum):
    draft = "draft"  # Trip is finished, but not submitted
    pending = "pending"  # Trip has been submitted, but neither approved or returned
    returned = "returned"  # Trip has errors. Payroll should leave a comment stating what to fix
    approved = "approved"  # Trip has been approved. No action needed by employee
    paid = "paid"  # Trip has been approved and "paid" by Payroll


class Trip(db.Model):
    __tablename__ = "trips"
    __table_args__ = {"extend_existing": True}

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String)
    distance: Mapped[float] = mapped_column(Float, nullable=False)
    user_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    status: Mapped[TripStatus] = mapped_column(
        Enum(TripStatus), default=TripStatus.draft, nullable=False
    )

    # Relationships
    user = relationship("User", back_populates="trips")
    expenses = relationship(
        "Expense", back_populates="trip", cascade="all, delete-orphan"
    )
    comments = relationship(
        "TripComment", back_populates="trip", cascade="all, delete-orphan"
    )

    @property
    def total_amount(self):
        return sum(expense.amount for expense in self.expenses)

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

class TripComment(db.Model):
    __tablename__ = "trip_comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    trip_id: Mapped[int] = mapped_column(ForeignKey("trips.id"), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, nullable=False
    )

    # Relationships
    trip = relationship("Trip", back_populates="comments")

    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)