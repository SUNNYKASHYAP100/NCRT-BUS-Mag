"""
Duties API — scheduling and roster management.
"""
from datetime import date, datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.models.duty import Duty
from app.models.vehicle import Vehicle
from app.models.user import User
from app.models.route import Route
from app.schemas.duty import DutyOut, DutyCreate, DutyPublish
from app.core.dependencies import get_current_user, require_role
from app.core.enums import UserRole

router = APIRouter()


async def _enrich_duty(duty: Duty, db: AsyncSession) -> DutyOut:
    """Add vehicle reg, driver name, route name to duty output."""
    vehicle_reg = driver_name = route_name = None

    v = await db.execute(select(Vehicle).where(Vehicle.id == duty.vehicle_id))
    vehicle = v.scalar_one_or_none()
    if vehicle:
        vehicle_reg = vehicle.reg_no

    d = await db.execute(select(User).where(User.id == duty.driver_id))
    driver = d.scalar_one_or_none()
    if driver:
        driver_name = driver.full_name

    r = await db.execute(select(Route).where(Route.id == duty.route_id))
    route = r.scalar_one_or_none()
    if route:
        route_name = route.name

    return DutyOut(
        id=duty.id, date=duty.date, vehicle_id=duty.vehicle_id,
        driver_id=duty.driver_id, conductor_id=duty.conductor_id,
        route_id=duty.route_id, depot_id=duty.depot_id,
        start_time=duty.start_time, end_time=duty.end_time,
        status=duty.status, ack_at=duty.ack_at,
        vehicle_reg=vehicle_reg, driver_name=driver_name, route_name=route_name,
    )


@router.get("/", response_model=List[DutyOut])
async def list_duties(
    duty_date: Optional[date] = None,
    depot_id: Optional[int] = None,
    driver_id: Optional[int] = None,
    week_start: Optional[date] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Duty)

    # Depot scoping
    if current_user.role == UserRole.DEPOT_MANAGER.value and current_user.depot_id:
        query = query.where(Duty.depot_id == current_user.depot_id)
    elif current_user.role == UserRole.DRIVER.value:
        query = query.where(Duty.driver_id == current_user.id)
    elif depot_id:
        query = query.where(Duty.depot_id == depot_id)

    if driver_id:
        query = query.where(Duty.driver_id == driver_id)

    if duty_date:
        query = query.where(Duty.date == duty_date)
    elif week_start:
        from datetime import timedelta
        week_end = week_start + timedelta(days=6)
        query = query.where(and_(Duty.date >= week_start, Duty.date <= week_end))

    result = await db.execute(query.order_by(Duty.date, Duty.start_time))
    duties = result.scalars().all()

    return [await _enrich_duty(d, db) for d in duties]


@router.post("/", response_model=DutyOut)
async def create_duty(
    data: DutyCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.DEPOT_MANAGER])),
):
    # Check for duplicate assignment
    existing = await db.execute(
        select(Duty).where(
            and_(Duty.driver_id == data.driver_id, Duty.date == data.date)
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Driver already has a duty on this date")

    duty = Duty(**data.model_dump(), status="draft")
    db.add(duty)
    await db.flush()
    await db.refresh(duty)
    return await _enrich_duty(duty, db)


@router.post("/publish")
async def publish_duties(
    data: DutyPublish,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.DEPOT_MANAGER])),
):
    """Publish draft duties so drivers can see them."""
    updated = 0
    for duty_id in data.duty_ids:
        result = await db.execute(select(Duty).where(Duty.id == duty_id))
        duty = result.scalar_one_or_none()
        if duty and duty.status == "draft":
            duty.status = "published"
            updated += 1
    return {"detail": f"{updated} duties published"}


@router.post("/{duty_id}/acknowledge")
async def acknowledge_duty(
    duty_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Driver acknowledges their duty."""
    result = await db.execute(select(Duty).where(Duty.id == duty_id))
    duty = result.scalar_one_or_none()
    if not duty:
        raise HTTPException(status_code=404, detail="Duty not found")
    if duty.driver_id != current_user.id:
        raise HTTPException(status_code=403, detail="This is not your duty")
    if duty.status != "published":
        raise HTTPException(status_code=400, detail="Duty is not in published state")

    duty.status = "acknowledged"
    duty.ack_at = datetime.now(timezone.utc)
    return {"detail": "Duty acknowledged"}
