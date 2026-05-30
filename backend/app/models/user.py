"""
User model — drivers, managers, operators, admins.
"""
from sqlalchemy import Column, Integer, String, ForeignKey
from app.database import Base


class User(Base):
    __tablename__ = "user"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(200), nullable=False)
    role = Column(String(30), nullable=False)  # driver, conductor, depot_manager, control_operator, admin
    depot_id = Column(Integer, ForeignKey("depot.id"), nullable=True)  # null for admin/control
    phone = Column(String(15), nullable=True)
