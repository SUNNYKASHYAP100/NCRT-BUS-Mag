"""
Vehicles API — CRUD for vehicles.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.models.vehicle import Vehicle
from app.schemas.vehicle import VehicleOut, VehicleCreate
from app.core.dependencies import get_current_user, require_role
from app.core.enums import UserRole
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=List[VehicleOut])
async def list_vehicles(
    depot_id: Optional[int] = None,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List vehicles, optionally filtered by depot and status."""
    query = select(Vehicle)

    # Depot-scoped access
    if current_user.role in (UserRole.DEPOT_MANAGER.value, UserRole.DRIVER.value, UserRole.CONDUCTOR.value):
        if current_user.depot_id:
            query = query.where(Vehicle.depot_id == current_user.depot_id)
    elif depot_id:
        query = query.where(Vehicle.depot_id == depot_id)

    if status:
        query = query.where(Vehicle.status == status)

    result = await db.execute(query.order_by(Vehicle.reg_no))
    return result.scalars().all()


@router.get("/{vehicle_id}", response_model=VehicleOut)
async def get_vehicle(
    vehicle_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Vehicle).where(Vehicle.id == vehicle_id))
    vehicle = result.scalar_one_or_none()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return vehicle


@router.post("/", response_model=VehicleOut)
async def create_vehicle(
    data: VehicleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    vehicle = Vehicle(**data.model_dump())
    db.add(vehicle)
    await db.flush()
    await db.refresh(vehicle)
    return vehicle
