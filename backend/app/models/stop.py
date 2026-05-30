"""
Stop model — bus stops along routes.
"""
from sqlalchemy import Column, Integer, String, Float
from app.database import Base


class Stop(Base):
    __tablename__ = "stop"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)
