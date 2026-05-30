"""
RouteStop model — junction table for route-to-stop with sequence and timing.
"""
from sqlalchemy import Column, Integer, ForeignKey
from app.database import Base


class RouteStop(Base):
    __tablename__ = "route_stop"

    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("route.id", ondelete="CASCADE"), nullable=False)
    stop_id = Column(Integer, ForeignKey("stop.id"), nullable=False)
    sequence = Column(Integer, nullable=False)  # Order of stop on the route (1, 2, 3...)
    planned_offset_min = Column(Integer, nullable=False, default=0)  # Minutes from route start
