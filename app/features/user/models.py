import enum
from sqlalchemy import Table, Column, ForeignKey, Integer, String, Enum, select
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.extensions import db
from flask_login import UserMixin

class Role(enum.Enum):
    employee = "employee"
    auditor = "auditor"
    payroll = "payroll"

user_roles = Table(
    "user_roles",
    db.Model.metadata,
    Column("user_id", ForeignKey("users.id"), primary_key=True),
    Column("role", Enum(Role), primary_key=True),
)

class User(UserMixin, db.Model):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    trips = relationship("Trip", back_populates="user", cascade="all, delete-orphan")
    line_items = relationship("LineItem", back_populates="payee")
    
    def __init__(self, **kwargs):
        for k, v in kwargs.items():
            setattr(self, k, v)

    @property
    def roles(self):
        roles = db.session.execute(select(user_roles).filter_by(user_id = self.id)).all()
        return [row.role for row in roles]