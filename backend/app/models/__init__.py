"""
Import all models so Alembic and the app can discover them.
"""
from app.models.depot import Depot
from app.models.vehicle import Vehicle
from app.models.user import User
from app.models.stop import Stop
from app.models.route import Route
from app.models.route_stop import RouteStop
from app.models.duty import Duty
from app.models.gps_ping import GpsPing
from app.models.incident import Incident
from app.models.incident_event import IncidentEvent
from app.models.notice import Notice
from app.models.notice_read import NoticeRead

__all__ = [
    "Depot", "Vehicle", "User", "Stop", "Route", "RouteStop",
    "Duty", "GpsPing", "Incident", "IncidentEvent", "Notice", "NoticeRead",
]
