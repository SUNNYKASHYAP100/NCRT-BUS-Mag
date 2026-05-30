"""
Notice model — admin-published messages for drivers.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.database import Base


class Notice(Base):
    __tablename__ = "notice"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(300), nullable=False)
    body = Column(Text, nullable=False)
    audience_json = Column(Text, nullable=False, default='{"target": "all"}')
    publish_at = Column(DateTime, nullable=True)
    created_by = Column(Integer, ForeignKey("user.id"), nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    require_ack = Column(Integer, nullable=False, default=0)  # 0=no, 1=yes
