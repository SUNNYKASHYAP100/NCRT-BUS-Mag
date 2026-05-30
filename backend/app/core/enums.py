"""
Enumerations used across the system.
"""
import enum


class UserRole(str, enum.Enum):
    DRIVER = "driver"
    CONDUCTOR = "conductor"
    DEPOT_MANAGER = "depot_manager"
    CONTROL_OPERATOR = "control_operator"
    ADMIN = "admin"


class VehicleStatus(str, enum.Enum):
    ACTIVE = "active"
    MAINTENANCE = "maintenance"
    RETIRED = "retired"


class DutyStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ACKNOWLEDGED = "acknowledged"


class IncidentType(str, enum.Enum):
    BREAKDOWN = "breakdown"
    ACCIDENT = "accident"
    COMPLAINT = "complaint"
    OTHER = "other"


class IncidentSeverity(str, enum.Enum):
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"


class IncidentStatus(str, enum.Enum):
    OPEN = "open"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


# Valid status transitions for incidents
INCIDENT_TRANSITIONS = {
    IncidentStatus.OPEN: [IncidentStatus.ACKNOWLEDGED],
    IncidentStatus.ACKNOWLEDGED: [IncidentStatus.IN_PROGRESS],
    IncidentStatus.IN_PROGRESS: [IncidentStatus.RESOLVED],
    IncidentStatus.RESOLVED: [IncidentStatus.CLOSED],
    IncidentStatus.CLOSED: [],
}
