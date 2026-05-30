"""
Depots API — CRUD for depots.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.models.depot import Depot
from app.schemas.depot import DepotOut, DepotCreate
from app.core.dependencies import get_current_user, require_role
from app.core.enums import UserRole
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=List[DepotOut])
async def list_depots(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all depots. Depot managers only see their own depot."""
    query = select(Depot)
    if current_user.role in (UserRole.DEPOT_MANAGER.value, UserRole.DRIVER.value, UserRole.CONDUCTOR.value):
        if current_user.depot_id:
            query = query.where(Depot.id == current_user.depot_id)
    result = await db.execute(query.order_by(Depot.name))
    return result.scalars().all()


@router.get("/{depot_id}", response_model=DepotOut)
async def get_depot(
    depot_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Depot).where(Depot.id == depot_id))
    depot = result.scalar_one_or_none()
    if not depot:
        raise HTTPException(status_code=404, detail="Depot not found")
    return depot


@router.post("/", response_model=DepotOut)
async def create_depot(
    data: DepotCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    depot = Depot(**data.model_dump())
    db.add(depot)
    await db.flush()
    await db.refresh(depot)
    return depot
