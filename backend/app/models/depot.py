"""
Depot model — bus depots with geo coordinates and polygon boundary.
"""
from sqlalchemy import Column, Integer, String, Float, Text
from app.database import Base


class Depot(Base):
    __tablename__ = "depot"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, nullable=False)
    name = Column(String(200), nullable=False)
    location_lat = Column(Float, nullable=False)
    location_lng = Column(Float, nullable=False)
    polygon_geojson = Column(Text, nullable=True)  # GeoJSON string for depot boundary
