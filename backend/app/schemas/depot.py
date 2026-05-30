"""
Depot Pydantic schemas.
"""
from pydantic import BaseModel
from typing import Optional


class DepotOut(BaseModel):
    id: int
    code: str
    name: str
    location_lat: float
    location_lng: float
    polygon_geojson: Optional[str] = None

    class Config:
        from_attributes = True


class DepotCreate(BaseModel):
    code: str
    name: str
    location_lat: float
    location_lng: float
    polygon_geojson: Optional[str] = None
