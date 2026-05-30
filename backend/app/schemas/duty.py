"""
Duty Pydantic schemas.
"""
from pydantic import BaseModel
from typing import Optional
from datetime import date, time, datetime


class DutyOut(BaseModel):
    id: int
    date: date
    vehicle_id: int
    driver_id: int
    conductor_id: Optional[int] = None
    route_id: int
    depot_id: int
    start_time: time
    end_time: time
    status: str
    ack_at: Optional[datetime] = None
    # Enriched fields
    vehicle_reg: Optional[str] = None
    driver_name: Optional[str] = None
    route_name: Optional[str] = None

    class Config:
        from_attributes = True


class DutyCreate(BaseModel):
    date: date
    vehicle_id: int
    driver_id: int
    conductor_id: Optional[int] = None
    route_id: int
    depot_id: int
    start_time: time
    end_time: time


class DutyPublish(BaseModel):
    duty_ids: list[int]
