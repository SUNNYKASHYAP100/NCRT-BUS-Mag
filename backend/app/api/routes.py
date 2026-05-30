"""
Routes API — CRUD for bus routes with stops.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.models.route import Route
from app.models.route_stop import RouteStop
from app.models.stop import Stop
from app.schemas.route import RouteOut, RouteCreate, RouteStopOut, StopOut, StopCreate
from app.core.dependencies import get_current_user, require_role
from app.core.enums import UserRole
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=List[RouteOut])
async def list_routes(
    depot_id: int = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Route)
    if depot_id:
        query = query.where(Route.depot_id == depot_id)
    if current_user.role == UserRole.DEPOT_MANAGER.value and current_user.depot_id:
        query = query.where(Route.depot_id == current_user.depot_id)

    result = await db.execute(query.order_by(Route.code))
    routes = result.scalars().all()

    # Enrich stops with names/coords
    out = []
    for route in routes:
        stops_out = []
        for rs in route.route_stops:
            stop_result = await db.execute(select(Stop).where(Stop.id == rs.stop_id))
            stop = stop_result.scalar_one_or_none()
            stops_out.append(RouteStopOut(
                id=rs.id,
                stop_id=rs.stop_id,
                stop_name=stop.name if stop else None,
                stop_lat=stop.lat if stop else None,
                stop_lng=stop.lng if stop else None,
                sequence=rs.sequence,
                planned_offset_min=rs.planned_offset_min,
            ))
        out.append(RouteOut(
            id=route.id,
            code=route.code,
            name=route.name,
            depot_id=route.depot_id,
            stops=stops_out,
        ))
    return out


@router.get("/{route_id}", response_model=RouteOut)
async def get_route(
    route_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Route).where(Route.id == route_id))
    route = result.scalar_one_or_none()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")

    stops_out = []
    for rs in route.route_stops:
        stop_result = await db.execute(select(Stop).where(Stop.id == rs.stop_id))
        stop = stop_result.scalar_one_or_none()
        stops_out.append(RouteStopOut(
            id=rs.id,
            stop_id=rs.stop_id,
            stop_name=stop.name if stop else None,
            stop_lat=stop.lat if stop else None,
            stop_lng=stop.lng if stop else None,
            sequence=rs.sequence,
            planned_offset_min=rs.planned_offset_min,
        ))

    return RouteOut(
        id=route.id, code=route.code, name=route.name,
        depot_id=route.depot_id, stops=stops_out,
    )


@router.post("/", response_model=RouteOut)
async def create_route(
    data: RouteCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    route = Route(code=data.code, name=data.name, depot_id=data.depot_id)
    db.add(route)
    await db.flush()

    for s in data.stops:
        rs = RouteStop(
            route_id=route.id, stop_id=s.stop_id,
            sequence=s.sequence, planned_offset_min=s.planned_offset_min,
        )
        db.add(rs)

    await db.flush()
    await db.refresh(route)
    return RouteOut(id=route.id, code=route.code, name=route.name, depot_id=route.depot_id, stops=[])


@router.delete("/{route_id}")
async def delete_route(
    route_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    result = await db.execute(select(Route).where(Route.id == route_id))
    route = result.scalar_one_or_none()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    await db.delete(route)
    return {"detail": "Route deleted"}


# --- Stops sub-endpoints ---

@router.get("/stops/all", response_model=List[StopOut])
async def list_stops(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Stop).order_by(Stop.name))
    return result.scalars().all()


@router.post("/stops", response_model=StopOut)
async def create_stop(
    data: StopCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    stop = Stop(**data.model_dump())
    db.add(stop)
    await db.flush()
    await db.refresh(stop)
    return stop
