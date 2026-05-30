"""
GpsPing model — periodic GPS location reports from vehicles.
"""
from sqlalchemy import Column, Integer, Float, Boolean, DateTime, ForeignKey, Index
from app.database import Base


class GpsPing(Base):
    __tablename__ = "gps_ping"

    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicle.id"), nullable=False)
    ts = Column(DateTime, nullable=False, index=True)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
    speed_kmh = Column(Float, nullable=True, default=0)
    ignition_on = Column(Boolean, nullable=True, default=True)

    # Composite index for "last N pings of this vehicle" queries
    __table_args__ = (
        Index("idx_gps_ping_vehicle_ts", "vehicle_id", ts.desc()),
    )
