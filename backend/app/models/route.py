"""
Route model — bus routes connecting stops, assigned to depots.
"""
from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Route(Base):
    __tablename__ = "route"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(200), nullable=False)
    depot_id = Column(Integer, ForeignKey("depot.id"), nullable=False)

    # Relationship to ordered stops
    route_stops = relationship("RouteStop", order_by="RouteStop.sequence", lazy="selectin")
