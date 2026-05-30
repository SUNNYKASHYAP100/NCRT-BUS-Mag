"""
Notices / CMS API — publish and track notices.
"""
import json
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.models.notice import Notice
from app.models.notice_read import NoticeRead
from app.models.user import User
from app.schemas.notice import NoticeOut, NoticeCreate, NoticeReceiptList, NoticeReadOut
from app.core.dependencies import get_current_user, require_role
from app.core.enums import UserRole

router = APIRouter()


def _user_matches_audience(user: User, audience_json: str) -> bool:
    """Check if a user belongs to the target audience of a notice."""
    try:
        audience = json.loads(audience_json)
    except json.JSONDecodeError:
        return True  # default to showing if audience is malformed

    target = audience.get("target", "all")
    if target == "all":
        return True
    if target == "depot" and audience.get("depot_id"):
        return user.depot_id == audience["depot_id"]
    if target == "role" and audience.get("role"):
        return user.role == audience["role"]
    return True


@router.get("/", response_model=List[NoticeOut])
async def list_notices(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List notices visible to the current user."""
    now = datetime.now(timezone.utc)
    query = select(Notice).where(
        (Notice.publish_at == None) | (Notice.publish_at <= now)
    ).order_by(Notice.created_at.desc())

    result = await db.execute(query)
    notices = result.scalars().all()

    out = []
    for notice in notices:
        # For non-admin users, filter by audience
        if current_user.role != UserRole.ADMIN.value:
            if not _user_matches_audience(current_user, notice.audience_json):
                continue

        # Count reads
        read_count_result = await db.execute(
            select(func.count()).select_from(NoticeRead)
            .where(NoticeRead.notice_id == notice.id)
        )
        read_count = read_count_result.scalar() or 0

        # Check if current user has read
        my_read = await db.execute(
            select(NoticeRead).where(
                and_(NoticeRead.notice_id == notice.id, NoticeRead.user_id == current_user.id)
            )
        )
        is_read = my_read.scalar_one_or_none() is not None

        out.append(NoticeOut(
            id=notice.id, title=notice.title, body=notice.body,
            audience_json=notice.audience_json, publish_at=notice.publish_at,
            created_by=notice.created_by, created_at=notice.created_at,
            require_ack=notice.require_ack, read_count=read_count,
            is_read=is_read,
        ))

    return out


@router.get("/{notice_id}", response_model=NoticeOut)
async def get_notice(
    notice_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Notice).where(Notice.id == notice_id))
    notice = result.scalar_one_or_none()
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")

    my_read = await db.execute(
        select(NoticeRead).where(
            and_(NoticeRead.notice_id == notice.id, NoticeRead.user_id == current_user.id)
        )
    )
    is_read = my_read.scalar_one_or_none() is not None

    read_count_result = await db.execute(
        select(func.count()).select_from(NoticeRead)
        .where(NoticeRead.notice_id == notice.id)
    )
    read_count = read_count_result.scalar() or 0

    return NoticeOut(
        id=notice.id, title=notice.title, body=notice.body,
        audience_json=notice.audience_json, publish_at=notice.publish_at,
        created_by=notice.created_by, created_at=notice.created_at,
        require_ack=notice.require_ack, read_count=read_count,
        is_read=is_read,
    )


@router.post("/", response_model=NoticeOut)
async def create_notice(
    data: NoticeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    notice = Notice(
        title=data.title, body=data.body, audience_json=data.audience_json,
        publish_at=data.publish_at, created_by=current_user.id,
        require_ack=data.require_ack,
    )
    db.add(notice)
    await db.flush()
    await db.refresh(notice)
    return NoticeOut(
        id=notice.id, title=notice.title, body=notice.body,
        audience_json=notice.audience_json, publish_at=notice.publish_at,
        created_by=notice.created_by, created_at=notice.created_at,
        require_ack=notice.require_ack,
    )


@router.post("/{notice_id}/read")
async def mark_notice_read(
    notice_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Mark a notice as read by the current user."""
    # Check notice exists
    result = await db.execute(select(Notice).where(Notice.id == notice_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Notice not found")

    # Check if already read
    existing = await db.execute(
        select(NoticeRead).where(
            and_(NoticeRead.notice_id == notice_id, NoticeRead.user_id == current_user.id)
        )
    )
    if existing.scalar_one_or_none():
        return {"detail": "Already marked as read"}

    nr = NoticeRead(notice_id=notice_id, user_id=current_user.id)
    db.add(nr)
    return {"detail": "Notice marked as read"}


@router.get("/{notice_id}/receipts", response_model=NoticeReceiptList)
async def get_notice_receipts(
    notice_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN])),
):
    """Get read receipts for a notice (admin only)."""
    result = await db.execute(select(Notice).where(Notice.id == notice_id))
    notice = result.scalar_one_or_none()
    if not notice:
        raise HTTPException(status_code=404, detail="Notice not found")

    # Get all reads
    reads_result = await db.execute(
        select(NoticeRead, User)
        .join(User, User.id == NoticeRead.user_id)
        .where(NoticeRead.notice_id == notice_id)
    )
    reads = []
    read_user_ids = set()
    for nr, user in reads_result.all():
        reads.append(NoticeReadOut(
            user_id=user.id, user_name=user.full_name, read_at=nr.read_at,
        ))
        read_user_ids.add(user.id)

    # Get targeted audience who haven't read
    audience = json.loads(notice.audience_json)
    target = audience.get("target", "all")

    unread_query = select(User)
    if target == "depot" and audience.get("depot_id"):
        unread_query = unread_query.where(User.depot_id == audience["depot_id"])
    elif target == "role" and audience.get("role"):
        unread_query = unread_query.where(User.role == audience["role"])

    unread_result = await db.execute(unread_query)
    unread = []
    for user in unread_result.scalars().all():
        if user.id not in read_user_ids:
            unread.append({"user_id": user.id, "user_name": user.full_name})

    return NoticeReceiptList(
        notice_id=notice.id, title=notice.title,
        read=reads, unread=unread,
    )
