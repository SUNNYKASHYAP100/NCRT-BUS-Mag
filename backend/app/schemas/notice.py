"""
Notice / CMS Pydantic schemas.
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class NoticeReadOut(BaseModel):
    user_id: int
    user_name: Optional[str] = None
    read_at: datetime

    class Config:
        from_attributes = True


class NoticeOut(BaseModel):
    id: int
    title: str
    body: str
    audience_json: str
    publish_at: Optional[datetime] = None
    created_by: int
    created_at: datetime
    require_ack: int
    read_count: Optional[int] = 0
    total_audience: Optional[int] = 0
    is_read: Optional[bool] = False

    class Config:
        from_attributes = True


class NoticeCreate(BaseModel):
    title: str
    body: str
    audience_json: str = '{"target": "all"}'
    publish_at: Optional[datetime] = None
    require_ack: int = 0


class NoticeReceiptList(BaseModel):
    notice_id: int
    title: str
    read: List[NoticeReadOut] = []
    unread: List[dict] = []
