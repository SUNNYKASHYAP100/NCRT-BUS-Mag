"""
GPS / AVLS Pydantic schemas.
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class GpsPingOut(BaseModel):
    id: int
    vehicle_id: int
    ts: datetime
    lat: float
    lng: float
    speed_kmh: Optional[float] = 0
    ignition_on: Optional[bool] = True

    class Config:
        from_attributes = True


class LiveVehicle(BaseModel):
    """A vehicle's latest position for the live map."""
    vehicle_id: int
    reg_no: str
    depot_id: int
    lat: float
    lng: float
    speed_kmh: float
    ts: datetime
    driver_name: Optional[str] = None
    route_name: Optional[str] = None
