"""
Incidents API — IMS module with status workflow.
"""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.models.incident import Incident
from app.models.incident_event import IncidentEvent
from app.models.user import User
from app.models.vehicle import Vehicle
from app.schemas.incident import (
    IncidentOut, IncidentCreate, IncidentStatusUpdate,
    IncidentAssign, IncidentEventOut,
)
from app.core.dependencies import get_current_user, require_role
from app.core.enums import UserRole, IncidentStatus, INCIDENT_TRANSITIONS

router = APIRouter()


async def _enrich_incident(incident: Incident, db: AsyncSession, include_events: bool = False) -> IncidentOut:
    """Enrich incident with names and optionally events."""
    raised_by_name = assigned_to_name = vehicle_reg = None

    u = await db.execute(select(User).where(User.id == incident.raised_by))
    raiser = u.scalar_one_or_none()
    if raiser:
        raised_by_name = raiser.full_name

    if incident.assigned_to:
        a = await db.execute(select(User).where(User.id == incident.assigned_to))
        assignee = a.scalar_one_or_none()
        if assignee:
            assigned_to_name = assignee.full_name

    if incident.vehicle_id:
        v = await db.execute(select(Vehicle).where(Vehicle.id == incident.vehicle_id))
        vehicle = v.scalar_one_or_none()
        if vehicle:
            vehicle_reg = vehicle.reg_no

    events = []
    if include_events:
        ev_result = await db.execute(
            select(IncidentEvent)
            .where(IncidentEvent.incident_id == incident.id)
            .order_by(IncidentEvent.ts.asc())
        )
        for ev in ev_result.scalars().all():
            actor_name = None
            au = await db.execute(select(User).where(User.id == ev.actor_id))
            actor = au.scalar_one_or_none()
            if actor:
                actor_name = actor.full_name
            events.append(IncidentEventOut(
                id=ev.id, incident_id=ev.incident_id, ts=ev.ts,
                actor_id=ev.actor_id, actor_name=actor_name,
                from_status=ev.from_status, to_status=ev.to_status, note=ev.note,
            ))

    return IncidentOut(
        id=incident.id, type=incident.type, severity=incident.severity,
        status=incident.status, raised_by=incident.raised_by,
        raised_by_name=raised_by_name, assigned_to=incident.assigned_to,
        assigned_to_name=assigned_to_name, vehicle_id=incident.vehicle_id,
        vehicle_reg=vehicle_reg, depot_id=incident.depot_id,
        description=incident.description,
        location_lat=incident.location_lat, location_lng=incident.location_lng,
        created_at=incident.created_at, resolved_at=incident.resolved_at,
        events=events,
    )


@router.get("/", response_model=List[IncidentOut])
async def list_incidents(
    status: Optional[str] = None,
    severity: Optional[str] = None,
    depot_id: Optional[int] = None,
    mine_only: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Incident)

    # Depot scoping
    if current_user.role == UserRole.DEPOT_MANAGER.value and current_user.depot_id:
        query = query.where(Incident.depot_id == current_user.depot_id)
    elif current_user.role == UserRole.DRIVER.value:
        query = query.where(Incident.raised_by == current_user.id)
    elif depot_id:
        query = query.where(Incident.depot_id == depot_id)

    if status:
        query = query.where(Incident.status == status)
    if severity:
        query = query.where(Incident.severity == severity)
    if mine_only:
        query = query.where(Incident.raised_by == current_user.id)

    result = await db.execute(query.order_by(Incident.created_at.desc()))
    incidents = result.scalars().all()
    return [await _enrich_incident(i, db) for i in incidents]


@router.get("/{incident_id}", response_model=IncidentOut)
async def get_incident(
    incident_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Incident).where(Incident.id == incident_id))
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return await _enrich_incident(incident, db, include_events=True)


@router.post("/", response_model=IncidentOut)
async def create_incident(
    data: IncidentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    depot_id = data.depot_id or current_user.depot_id
    if not depot_id:
        raise HTTPException(status_code=400, detail="Depot ID is required")

    incident = Incident(
        type=data.type, severity=data.severity, status="open",
        raised_by=current_user.id, depot_id=depot_id,
        description=data.description, vehicle_id=data.vehicle_id,
        location_lat=data.location_lat, location_lng=data.location_lng,
    )
    db.add(incident)
    await db.flush()

    # Create initial event
    event = IncidentEvent(
        incident_id=incident.id, actor_id=current_user.id,
        from_status=None, to_status="open", note="Incident raised",
    )
    db.add(event)
    await db.flush()
    await db.refresh(incident)
    return await _enrich_incident(incident, db)


@router.put("/{incident_id}/status", response_model=IncidentOut)
async def update_incident_status(
    incident_id: int,
    data: IncidentStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([
        UserRole.ADMIN, UserRole.DEPOT_MANAGER, UserRole.CONTROL_OPERATOR
    ])),
):
    result = await db.execute(select(Incident).where(Incident.id == incident_id))
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    # Validate transition
    current = IncidentStatus(incident.status)
    try:
        new_status = IncidentStatus(data.status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status: {data.status}")

    if new_status not in INCIDENT_TRANSITIONS.get(current, []):
        raise HTTPException(
            status_code=400,
            detail=f"Cannot transition from {current.value} to {new_status.value}",
        )

    old_status = incident.status
    incident.status = new_status.value

    if new_status == IncidentStatus.RESOLVED:
        incident.resolved_at = datetime.now(timezone.utc)

    event = IncidentEvent(
        incident_id=incident.id, actor_id=current_user.id,
        from_status=old_status, to_status=new_status.value, note=data.note,
    )
    db.add(event)
    await db.flush()
    return await _enrich_incident(incident, db, include_events=True)


@router.put("/{incident_id}/assign", response_model=IncidentOut)
async def assign_incident(
    incident_id: int,
    data: IncidentAssign,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([
        UserRole.ADMIN, UserRole.DEPOT_MANAGER, UserRole.CONTROL_OPERATOR
    ])),
):
    result = await db.execute(select(Incident).where(Incident.id == incident_id))
    incident = result.scalar_one_or_none()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    incident.assigned_to = data.assigned_to

    event = IncidentEvent(
        incident_id=incident.id, actor_id=current_user.id,
        from_status=incident.status, to_status=incident.status,
        note=data.note or f"Assigned to user {data.assigned_to}",
    )
    db.add(event)
    await db.flush()
    return await _enrich_incident(incident, db, include_events=True)
