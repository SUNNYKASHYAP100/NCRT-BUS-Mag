"""
Vehicle Pydantic schemas.
"""
from pydantic import BaseModel
from typing import Optional


class VehicleOut(BaseModel):
    id: int
    reg_no: str
    depot_id: int
    status: str

    class Config:
        from_attributes = True


class VehicleCreate(BaseModel):
    reg_no: str
    depot_id: int
    status: str = "active"
