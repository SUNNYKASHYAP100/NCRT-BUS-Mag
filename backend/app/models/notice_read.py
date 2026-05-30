"""
NoticeRead model — tracks which users have read/acknowledged which notices.
"""
from sqlalchemy import Column, Integer, ForeignKey, DateTime
from sqlalchemy.sql import func
from app.database import Base


class NoticeRead(Base):
    __tablename__ = "notice_read"

    id = Column(Integer, primary_key=True, index=True)
    notice_id = Column(Integer, ForeignKey("notice.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    read_at = Column(DateTime, server_default=func.now(), nullable=False)
