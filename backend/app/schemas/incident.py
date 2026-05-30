"""
Incident & IncidentEvent Pydantic schemas.
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class IncidentEventOut(BaseModel):
    id: int
    incident_id: int
    ts: datetime
    actor_id: int
    actor_name: Optional[str] = None
    from_status: Optional[str] = None
    to_status: str
    note: Optional[str] = None

    class Config:
        from_attributes = True


class IncidentOut(BaseModel):
    id: int
    type: str
    severity: str
    status: str
    raised_by: int
    raised_by_name: Optional[str] = None
    assigned_to: Optional[int] = None
    assigned_to_name: Optional[str] = None
    vehicle_id: Optional[int] = None
    vehicle_reg: Optional[str] = None
    depot_id: int
    description: str
    location_lat: Optional[str] = None
    location_lng: Optional[str] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None
    events: List[IncidentEventOut] = []

    class Config:
        from_attributes = True


class IncidentCreate(BaseModel):
    type: str
    severity: str
    description: str
    vehicle_id: Optional[int] = None
    depot_id: Optional[int] = None
    location_lat: Optional[str] = None
    location_lng: Optional[str] = None


class IncidentStatusUpdate(BaseModel):
    status: str
    note: str


class IncidentAssign(BaseModel):
    assigned_to: int
    note: Optional[str] = None
