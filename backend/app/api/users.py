"""
Users API — admin user management.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.models.user import User
from app.schemas.auth import UserOut, UserCreate
from app.core.dependencies import get_current_user, require_role
from app.core.security import hash_password
from app.core.enums import UserRole

router = APIRouter()


@router.get("/", response_model=List[UserOut])
async def list_users(
    role: Optional[str] = None,
    depot_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List users. Depot managers see only their depot's users."""
    query = select(User)

    if current_user.role == UserRole.DEPOT_MANAGER.value and current_user.depot_id:
        query = query.where(User.depot_id == current_user.depot_id)
    elif depot_id:
        query = query.where(User.depot_id == depot_id)

    if role:
        query = query.where(User.role == role)

    result = await db.execute(query.order_by(User.full_name))
    return result.scalars().all()


@router.post("/", response_model=UserOut)
async def create_user(
    data: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    # Check if username exists
    result = await db.execute(select(User).where(User.username == data.username))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Username already exists")

    user = User(
        username=data.username,
        password_hash=hash_password(data.password),
        full_name=data.full_name,
        role=data.role,
        depot_id=data.depot_id,
        phone=data.phone,
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)
    return user
