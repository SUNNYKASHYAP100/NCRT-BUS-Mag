"""
IncidentEvent model — audit trail of status changes on an incident.
"""
from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.database import Base


class IncidentEvent(Base):
    __tablename__ = "incident_event"

    id = Column(Integer, primary_key=True, index=True)
    incident_id = Column(Integer, ForeignKey("incident.id", ondelete="CASCADE"), nullable=False, index=True)
    ts = Column(DateTime, server_default=func.now(), nullable=False)
    actor_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    from_status = Column(String(20), nullable=True)
    to_status = Column(String(20), nullable=False)
    note = Column(Text, nullable=True)
