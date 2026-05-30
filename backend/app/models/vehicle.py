"""
Vehicle model — buses assigned to depots.
"""
from sqlalchemy import Column, Integer, String, ForeignKey
from app.database import Base


class Vehicle(Base):
    __tablename__ = "vehicle"

    id = Column(Integer, primary_key=True, index=True)
    reg_no = Column(String(20), unique=True, nullable=False)
    depot_id = Column(Integer, ForeignKey("depot.id"), nullable=False)
    status = Column(String(20), nullable=False, default="active")  # active, maintenance, retired
