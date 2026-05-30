"""
Incident model — breakdowns, accidents, complaints tracked through a status workflow.
"""
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime, Index
from sqlalchemy.sql import func
from app.database import Base


class Incident(Base):
    __tablename__ = "incident"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String(30), nullable=False)  # breakdown, accident, complaint, other
    severity = Column(String(5), nullable=False)  # P1, P2, P3
    status = Column(String(20), nullable=False, default="open")
    raised_by = Column(Integer, ForeignKey("user.id"), nullable=False)
    assigned_to = Column(Integer, ForeignKey("user.id"), nullable=True)
    vehicle_id = Column(Integer, ForeignKey("vehicle.id"), nullable=True)
    depot_id = Column(Integer, ForeignKey("depot.id"), nullable=False)
    description = Column(Text, nullable=False)
    location_lat = Column(String(20), nullable=True)
    location_lng = Column(String(20), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    resolved_at = Column(DateTime, nullable=True)

    __table_args__ = (
        Index("idx_incident_status_depot", "status", "depot_id"),
    )
