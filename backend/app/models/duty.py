"""
Duty model — driver's daily assignment: one driver + one vehicle + one route.
"""
from sqlalchemy import Column, Integer, String, Date, Time, ForeignKey, DateTime
from app.database import Base


class Duty(Base):
    __tablename__ = "duty"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicle.id"), nullable=False)
    driver_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    conductor_id = Column(Integer, ForeignKey("user.id"), nullable=True)
    route_id = Column(Integer, ForeignKey("route.id"), nullable=False)
    depot_id = Column(Integer, ForeignKey("depot.id"), nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    status = Column(String(20), nullable=False, default="draft")  # draft, published, acknowledged
    ack_at = Column(DateTime, nullable=True)  # When driver acknowledged
