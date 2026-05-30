"""
GPS / AVLS API — live vehicle positions and history.
"""
from datetime import datetime, timedelta, timezone, date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, and_, text
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.models.gps_ping import GpsPing
from app.models.vehicle import Vehicle
from app.models.duty import Duty
from app.models.user import User
from app.models.route import Route
from app.schemas.gps import GpsPingOut, LiveVehicle
from app.core.dependencies import get_current_user
from app.core.enums import UserRole

router = APIRouter()


@router.get("/live", response_model=List[LiveVehicle])
async def get_live_positions(
    depot_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get the latest GPS ping for each active vehicle.
    Uses a subquery to find max(ts) per vehicle, then joins to get full ping data.
    """
    # Subquery: latest timestamp per vehicle
    latest_sub = (
        select(GpsPing.vehicle_id, func.max(GpsPing.ts).label("max_ts"))
        .group_by(GpsPing.vehicle_id)
        .subquery()
    )

    # Main query: join pings with latest timestamps and vehicle info
    query = (
        select(GpsPing, Vehicle)
        .join(latest_sub, and_(
            GpsPing.vehicle_id == latest_sub.c.vehicle_id,
            GpsPing.ts == latest_sub.c.max_ts,
        ))
        .join(Vehicle, Vehicle.id == GpsPing.vehicle_id)
        .where(Vehicle.status == "active")
    )

    # Filter by depot
    effective_depot = depot_id
    if current_user.role in (UserRole.DEPOT_MANAGER.value, UserRole.DRIVER.value):
        effective_depot = current_user.depot_id

    if effective_depot:
        query = query.where(Vehicle.depot_id == effective_depot)

    result = await db.execute(query)
    rows = result.all()

    # Enrich with driver and route from today's duty
    today = date.today()
    vehicles = []
    for ping, vehicle in rows:
        driver_name = None
        route_name = None

        duty_result = await db.execute(
            select(Duty).where(
                and_(Duty.vehicle_id == vehicle.id, Duty.date == today)
            ).limit(1)
        )
        duty = duty_result.scalar_one_or_none()
        if duty:
            d = await db.execute(select(User).where(User.id == duty.driver_id))
            driver = d.scalar_one_or_none()
            if driver:
                driver_name = driver.full_name
            r = await db.execute(select(Route).where(Route.id == duty.route_id))
            route = r.scalar_one_or_none()
            if route:
                route_name = route.name

        vehicles.append(LiveVehicle(
            vehicle_id=vehicle.id,
            reg_no=vehicle.reg_no,
            depot_id=vehicle.depot_id,
            lat=ping.lat,
            lng=ping.lng,
            speed_kmh=ping.speed_kmh or 0,
            ts=ping.ts,
            driver_name=driver_name,
            route_name=route_name,
        ))

    return vehicles


@router.get("/vehicle/{vehicle_id}/trail", response_model=List[GpsPingOut])
async def get_vehicle_trail(
    vehicle_id: int,
    minutes: int = Query(default=30, le=120),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get the last N minutes of GPS pings for a vehicle."""
    since = datetime.now(timezone.utc) - timedelta(minutes=minutes)
    result = await db.execute(
        select(GpsPing)
        .where(and_(GpsPing.vehicle_id == vehicle_id, GpsPing.ts >= since))
        .order_by(GpsPing.ts.asc())
    )
    return result.scalars().all()


@router.get("/vehicle/{vehicle_id}/history", response_model=List[GpsPingOut])
async def get_vehicle_history(
    vehicle_id: int,
    history_date: date = Query(..., alias="date"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get full day GPS history for a vehicle on a specific date."""
    start = datetime.combine(history_date, datetime.min.time())
    end = datetime.combine(history_date, datetime.max.time())
    result = await db.execute(
        select(GpsPing)
        .where(and_(
            GpsPing.vehicle_id == vehicle_id,
            GpsPing.ts >= start,
            GpsPing.ts <= end,
        ))
        .order_by(GpsPing.ts.asc())
    )
    return result.scalars().all()
