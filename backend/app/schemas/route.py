"""
Route & RouteStop Pydantic schemas.
"""
from pydantic import BaseModel
from typing import List, Optional


class RouteStopOut(BaseModel):
    id: int
    stop_id: int
    stop_name: Optional[str] = None
    stop_lat: Optional[float] = None
    stop_lng: Optional[float] = None
    sequence: int
    planned_offset_min: int

    class Config:
        from_attributes = True


class RouteStopCreate(BaseModel):
    stop_id: int
    sequence: int
    planned_offset_min: int = 0


class RouteOut(BaseModel):
    id: int
    code: str
    name: str
    depot_id: int
    stops: List[RouteStopOut] = []

    class Config:
        from_attributes = True


class RouteCreate(BaseModel):
    code: str
    name: str
    depot_id: int
    stops: List[RouteStopCreate] = []


class StopOut(BaseModel):
    id: int
    name: str
    lat: float
    lng: float

    class Config:
        from_attributes = True


class StopCreate(BaseModel):
    name: str
    lat: float
    lng: float
