"""
Seed script — populates the database with realistic dummy data.

Run with: python -m seed.seed_data
Idempotent: checks if data already exists before seeding.
"""
import os
import sys
import json
import random
from datetime import datetime, date, time, timedelta, timezone

from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import Session

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import Base
from app.core.security import hash_password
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
from app.config import settings

DATABASE_URL = settings.database_url_sync

engine = create_engine(DATABASE_URL)

# ============================================================
# SEED DATA DEFINITIONS
# ============================================================

DEPOTS = [
    {"code": "NDA37", "name": "Noida Sector 37 Depot", "lat": 28.5706, "lng": 77.3218},
    {"code": "ANVR", "name": "Anand Vihar Depot", "lat": 28.6469, "lng": 77.3164},
    {"code": "GZB", "name": "Ghaziabad Depot", "lat": 28.6692, "lng": 77.4538},
    {"code": "SKK", "name": "Sarai Kale Khan Depot", "lat": 28.5894, "lng": 77.2567},
    {"code": "MRTS", "name": "Meerut South Depot", "lat": 28.9467, "lng": 77.7000},
]

# Real NCR stops with actual coordinates
STOPS_DATA = [
    # Noida corridor
    ("Noida Sector 37 Bus Stand", 28.5706, 77.3218),
    ("Noida Sector 18 Metro", 28.5700, 77.3260),
    ("Noida Sector 15 Metro", 28.5830, 77.3160),
    ("Noida Sector 16A", 28.5780, 77.3100),
    ("Noida City Centre Metro", 28.5745, 77.3563),
    ("Noida Sector 62", 28.6270, 77.3650),
    ("Noida Electronic City", 28.6246, 77.3641),
    ("Botanical Garden Metro", 28.5633, 77.3340),
    ("Noida Sector 52", 28.5970, 77.3370),
    ("Noida Sector 76", 28.5690, 77.3930),
    # Anand Vihar corridor
    ("Anand Vihar ISBT", 28.6469, 77.3164),
    ("Karkardooma Court", 28.6510, 77.3020),
    ("Preet Vihar Metro", 28.6380, 77.2930),
    ("Nirman Vihar Metro", 28.6350, 77.2860),
    ("Laxmi Nagar Metro", 28.6300, 77.2770),
    ("Akshardham Temple", 28.6127, 77.2773),
    ("IP Extension", 28.6280, 77.3100),
    ("Mayur Vihar Phase 1", 28.6050, 77.2970),
    ("Mayur Vihar Phase 3", 28.6100, 77.3200),
    ("Vaishali Metro", 28.6450, 77.3370),
    # Ghaziabad corridor
    ("Ghaziabad Bus Stand", 28.6692, 77.4538),
    ("Raj Nagar Extension", 28.6890, 77.4380),
    ("Kaushambi Metro", 28.6380, 77.3250),
    ("Vaishali Sector 4", 28.6420, 77.3380),
    ("Indirapuram Shakti Khand", 28.6340, 77.3600),
    ("Indirapuram Ahinsa Khand", 28.6280, 77.3700),
    ("Crossing Republik", 28.6196, 77.4088),
    ("Mohan Nagar", 28.6679, 77.4340),
    ("RDC Raj Nagar", 28.6790, 77.4500),
    ("Wave City Center", 28.5800, 77.4200),
    # Delhi corridor
    ("Sarai Kale Khan ISBT", 28.5894, 77.2567),
    ("Hazrat Nizamuddin", 28.5869, 77.2471),
    ("Pragati Maidan", 28.6189, 77.2474),
    ("ITO", 28.6289, 77.2410),
    ("Mandi House Metro", 28.6260, 77.2350),
    ("Rajiv Chowk Metro", 28.6328, 77.2197),
    ("Kashmere Gate ISBT", 28.6672, 77.2284),
    ("ISBT Kashmere Gate", 28.6672, 77.2290),
    ("Delhi Gate", 28.6383, 77.2407),
    ("Jama Masjid", 28.6507, 77.2334),
    # Meerut corridor (RRTS stations)
    ("Meerut South RRTS", 28.9467, 77.7000),
    ("Meerut Central", 28.9850, 77.7050),
    ("Shatabdi Nagar", 28.9380, 77.6900),
    ("Partapur", 28.9570, 77.6850),
    ("Modinagar", 28.8330, 77.5800),
    ("Muradnagar", 28.7770, 77.5100),
    ("Duhai", 28.7250, 77.4880),
    ("Guldhar", 28.6950, 77.4700),
    ("Sahibabad RRTS", 28.6810, 77.3660),
    ("New Ashok Nagar", 28.5910, 77.3100),
    # Extra stops for route variety
    ("Greater Noida West", 28.5690, 77.4230),
    ("Pari Chowk", 28.4700, 77.5030),
    ("Knowledge Park", 28.4730, 77.4900),
    ("Alpha 1 Greater Noida", 28.4750, 77.5050),
    ("Dadri Road", 28.5200, 77.4500),
    ("Sector 143 Noida", 28.5100, 77.3900),
    ("Sector 137 Noida", 28.5300, 77.3800),
    ("Sector 128 Noida", 28.5500, 77.3500),
    ("Film City Noida", 28.5400, 77.3600),
    ("Sector 71 Noida", 28.5770, 77.3800),
]

# Route definitions: (code, name, depot_code, stop_indices)
ROUTES_DEF = [
    ("R01", "Noida Sector 37 - City Centre Loop", "NDA37", [0, 1, 2, 3, 4, 8, 7, 0]),
    ("R02", "Noida Sector 37 - Sector 62 Express", "NDA37", [0, 1, 8, 6, 5, 9]),
    ("R03", "Noida South - Greater Noida", "NDA37", [0, 7, 58, 57, 56, 55, 50, 51]),
    ("R04", "Anand Vihar - Laxmi Nagar Shuttle", "ANVR", [10, 11, 12, 13, 14, 15]),
    ("R05", "Anand Vihar - Mayur Vihar Circuit", "ANVR", [10, 16, 17, 18, 19, 22]),
    ("R06", "Anand Vihar - Vaishali Connector", "ANVR", [10, 19, 22, 23, 24, 25]),
    ("R07", "Ghaziabad - Indirapuram Express", "GZB", [20, 27, 28, 24, 25, 26]),
    ("R08", "Ghaziabad - Noida Link", "GZB", [20, 27, 22, 19, 5, 8, 0]),
    ("R09", "Sarai Kale Khan - Central Delhi", "SKK", [30, 31, 32, 33, 34, 35]),
    ("R10", "Sarai Kale Khan - Kashmere Gate", "SKK", [30, 38, 39, 33, 36, 37]),
    ("R11", "Meerut RRTS Feeder North", "MRTS", [40, 42, 43, 41]),
    ("R12", "Meerut - Modinagar Link", "MRTS", [40, 42, 43, 44, 45]),
]


def seed_depots(session: Session):
    """Seed 5 depots."""
    for d in DEPOTS:
        existing = session.execute(select(Depot).where(Depot.code == d["code"])).scalar_one_or_none()
        if not existing:
            polygon = json.dumps({
                "type": "Polygon",
                "coordinates": [[
                    [d["lng"] - 0.005, d["lat"] - 0.005],
                    [d["lng"] + 0.005, d["lat"] - 0.005],
                    [d["lng"] + 0.005, d["lat"] + 0.005],
                    [d["lng"] - 0.005, d["lat"] + 0.005],
                    [d["lng"] - 0.005, d["lat"] - 0.005],
                ]]
            })
            session.add(Depot(
                code=d["code"], name=d["name"],
                location_lat=d["lat"], location_lng=d["lng"],
                polygon_geojson=polygon,
            ))
    session.commit()
    print(f"  ✅ Depots seeded: {session.execute(select(func.count()).select_from(Depot)).scalar()}")


def seed_vehicles(session: Session):
    """Seed ~50 vehicles across depots."""
    depots = session.execute(select(Depot)).scalars().all()
    existing_count = session.execute(select(func.count()).select_from(Vehicle)).scalar()
    if existing_count > 0:
        print(f"  ⏭️  Vehicles already seeded ({existing_count})")
        return

    states = ["DL", "UP", "HR"]
    vehicle_count = 0
    for depot in depots:
        num_vehicles = random.randint(8, 12)
        state = "UP" if "Noida" in depot.name or "Ghaziabad" in depot.name or "Meerut" in depot.name else "DL"
        for i in range(num_vehicles):
            reg = f"{state}-{random.randint(10,99)}-{random.choice('ABCDEFGH')}{random.choice('ABCDEFGH')}-{random.randint(1000,9999)}"
            session.add(Vehicle(reg_no=reg, depot_id=depot.id, status="active"))
            vehicle_count += 1

    session.commit()
    print(f"  ✅ Vehicles seeded: {vehicle_count}")


def seed_users(session: Session):
    """Seed ~80 users with known passwords."""
    existing = session.execute(select(func.count()).select_from(User)).scalar()
    if existing > 0:
        print(f"  ⏭️  Users already seeded ({existing})")
        return

    depots = session.execute(select(Depot)).scalars().all()
    pw_hash = hash_password("password")

    # Admins (3)
    for i in range(1, 4):
        session.add(User(
            username=f"admin{i}", password_hash=pw_hash,
            full_name=f"Admin User {i}", role="admin", phone=f"99000000{i:02d}",
        ))

    # Control operators (5)
    for i in range(1, 6):
        session.add(User(
            username=f"control{i}", password_hash=pw_hash,
            full_name=f"Control Operator {i}", role="control_operator",
            phone=f"99100000{i:02d}",
        ))

    # Depot managers (1 per depot)
    for depot in depots:
        session.add(User(
            username=f"manager_{depot.code.lower()}", password_hash=pw_hash,
            full_name=f"Manager {depot.name.split()[0]}", role="depot_manager",
            depot_id=depot.id, phone=f"9920000{depot.id:02d}",
        ))

    # Drivers (~12 per depot)
    driver_num = 1
    first_names = [
        "Rajesh", "Suresh", "Amit", "Pradeep", "Vikram", "Sanjay", "Manoj",
        "Arun", "Rakesh", "Deepak", "Rahul", "Vijay", "Ajay", "Mukesh",
        "Naresh", "Ramesh", "Dinesh", "Sunil", "Kapil", "Nitin", "Gaurav",
        "Rohit", "Sachin", "Mohit", "Harsh", "Pawan", "Ravi", "Ashok",
        "Yogesh", "Kishan", "Govind", "Lalit", "Bharat", "Chandra", "Dev",
        "Eshwar", "Firoz", "Ganesh", "Hari", "Ishaan", "Jagdish", "Karan",
        "Lakshman", "Mahesh", "Naveen", "Om", "Pankaj", "Qasim", "Raju",
        "Satish", "Tarun", "Umesh", "Vinod", "Waqar", "Yash", "Zaheer",
        "Arjun", "Balram", "Chirag", "Dhruv",
    ]
    last_names = [
        "Kumar", "Singh", "Sharma", "Verma", "Yadav", "Gupta", "Chauhan",
        "Patel", "Mishra", "Joshi", "Thakur", "Pandey", "Tiwari", "Dubey",
    ]

    for depot in depots:
        for i in range(12):
            fn = first_names[driver_num % len(first_names)]
            ln = last_names[driver_num % len(last_names)]
            session.add(User(
                username=f"driver{driver_num}", password_hash=pw_hash,
                full_name=f"{fn} {ln}", role="driver",
                depot_id=depot.id, phone=f"9800{driver_num:06d}",
            ))
            driver_num += 1

    session.commit()
    total = session.execute(select(func.count()).select_from(User)).scalar()
    print(f"  ✅ Users seeded: {total}")


def seed_stops(session: Session):
    """Seed ~60 bus stops."""
    existing = session.execute(select(func.count()).select_from(Stop)).scalar()
    if existing > 0:
        print(f"  ⏭️  Stops already seeded ({existing})")
        return

    for name, lat, lng in STOPS_DATA:
        session.add(Stop(name=name, lat=lat, lng=lng))

    session.commit()
    print(f"  ✅ Stops seeded: {len(STOPS_DATA)}")


def seed_routes(session: Session):
    """Seed 12 routes with stops."""
    existing = session.execute(select(func.count()).select_from(Route)).scalar()
    if existing > 0:
        print(f"  ⏭️  Routes already seeded ({existing})")
        return

    depots = {d.code: d.id for d in session.execute(select(Depot)).scalars().all()}
    stops = session.execute(select(Stop)).scalars().all()

    for code, name, depot_code, stop_indices in ROUTES_DEF:
        route = Route(code=code, name=name, depot_id=depots[depot_code])
        session.add(route)
        session.flush()

        offset = 0
        for seq, stop_idx in enumerate(stop_indices, 1):
            if stop_idx < len(stops):
                rs = RouteStop(
                    route_id=route.id, stop_id=stops[stop_idx].id,
                    sequence=seq, planned_offset_min=offset,
                )
                session.add(rs)
                offset += random.randint(5, 15)

    session.commit()
    print(f"  ✅ Routes seeded: {len(ROUTES_DEF)}")


def seed_duties(session: Session):
    """Seed one week of duties (yesterday through 5 days from now)."""
    existing = session.execute(select(func.count()).select_from(Duty)).scalar()
    if existing > 0:
        print(f"  ⏭️  Duties already seeded ({existing})")
        return

    depots = session.execute(select(Depot)).scalars().all()
    routes = session.execute(select(Route)).scalars().all()
    route_by_depot = {}
    for r in routes:
        route_by_depot.setdefault(r.depot_id, []).append(r)

    today = date.today()
    duty_count = 0

    for depot in depots:
        # Get drivers for this depot
        drivers = session.execute(
            select(User).where(User.depot_id == depot.id, User.role == "driver")
        ).scalars().all()

        # Get vehicles for this depot
        vehicles = session.execute(
            select(Vehicle).where(Vehicle.depot_id == depot.id, Vehicle.status == "active")
        ).scalars().all()

        depot_routes = route_by_depot.get(depot.id, [])
        if not drivers or not vehicles or not depot_routes:
            continue

        # Create duties for 7 days
        for day_offset in range(-1, 6):
            duty_date = today + timedelta(days=day_offset)
            num_duties = min(len(drivers), len(vehicles), len(depot_routes) * 2)

            for i in range(num_duties):
                start_hour = random.choice([6, 7, 8, 14, 15])
                start = time(start_hour, 0)
                end = time(start_hour + 8, 0)

                status = "published"
                ack_at = None
                if day_offset < 0:
                    status = "acknowledged"
                    ack_at = datetime.combine(duty_date, time(5, 30))
                elif day_offset == 0:
                    status = random.choice(["published", "acknowledged"])
                    if status == "acknowledged":
                        ack_at = datetime.combine(duty_date, time(5, 30))

                duty = Duty(
                    date=duty_date,
                    vehicle_id=vehicles[i % len(vehicles)].id,
                    driver_id=drivers[i % len(drivers)].id,
                    route_id=depot_routes[i % len(depot_routes)].id,
                    depot_id=depot.id,
                    start_time=start,
                    end_time=end,
                    status=status,
                    ack_at=ack_at,
                )
                session.add(duty)
                duty_count += 1

    session.commit()
    print(f"  ✅ Duties seeded: {duty_count}")


def seed_gps_history(session: Session):
    """Seed one day of GPS history for 10 vehicles (yesterday's trips)."""
    existing = session.execute(select(func.count()).select_from(GpsPing)).scalar()
    if existing > 0:
        print(f"  ⏭️  GPS history already seeded ({existing})")
        return

    yesterday = date.today() - timedelta(days=1)

    # Get duties from yesterday
    duties = session.execute(
        select(Duty).where(Duty.date == yesterday).limit(10)
    ).scalars().all()

    if not duties:
        # Create pings for first 10 vehicles anyway
        vehicles = session.execute(select(Vehicle).limit(10)).scalars().all()
        routes = session.execute(select(Route)).scalars().all()
        if not vehicles or not routes:
            print("  ⚠️  No vehicles/routes for GPS seeding")
            return

        ping_count = 0
        for vehicle in vehicles:
            route = random.choice(routes)
            route_stops = session.execute(
                select(RouteStop, Stop)
                .join(Stop, Stop.id == RouteStop.stop_id)
                .where(RouteStop.route_id == route.id)
                .order_by(RouteStop.sequence)
            ).all()

            if len(route_stops) < 2:
                continue

            # Generate pings along the route
            start_time = datetime.combine(yesterday, time(7, 0))
            coords = [(s.lat, s.lng) for _, s in route_stops]

            for i in range(len(coords) - 1):
                lat1, lng1 = coords[i]
                lat2, lng2 = coords[i + 1]
                # Interpolate 10 points between each pair of stops
                for j in range(10):
                    t = j / 10
                    lat = lat1 + (lat2 - lat1) * t + random.uniform(-0.001, 0.001)
                    lng = lng1 + (lng2 - lng1) * t + random.uniform(-0.001, 0.001)
                    speed = random.uniform(15, 45)
                    ts = start_time + timedelta(seconds=ping_count * 10)

                    session.add(GpsPing(
                        vehicle_id=vehicle.id, ts=ts,
                        lat=round(lat, 6), lng=round(lng, 6),
                        speed_kmh=round(speed, 1), ignition_on=True,
                    ))
                    ping_count += 1

        session.commit()
        print(f"  ✅ GPS history seeded: {ping_count} pings")
        return

    ping_count = 0
    for duty in duties:
        route_stops = session.execute(
            select(RouteStop, Stop)
            .join(Stop, Stop.id == RouteStop.stop_id)
            .where(RouteStop.route_id == duty.route_id)
            .order_by(RouteStop.sequence)
        ).all()

        if len(route_stops) < 2:
            continue

        start_time = datetime.combine(yesterday, duty.start_time)
        coords = [(s.lat, s.lng) for _, s in route_stops]

        for i in range(len(coords) - 1):
            lat1, lng1 = coords[i]
            lat2, lng2 = coords[i + 1]
            for j in range(10):
                t = j / 10
                lat = lat1 + (lat2 - lat1) * t + random.uniform(-0.0005, 0.0005)
                lng = lng1 + (lng2 - lng1) * t + random.uniform(-0.0005, 0.0005)
                speed = random.uniform(15, 45)
                ts = start_time + timedelta(seconds=ping_count * 10)

                session.add(GpsPing(
                    vehicle_id=duty.vehicle_id, ts=ts,
                    lat=round(lat, 6), lng=round(lng, 6),
                    speed_kmh=round(speed, 1), ignition_on=True,
                ))
                ping_count += 1

    session.commit()
    print(f"  ✅ GPS history seeded: {ping_count} pings")


def seed_incidents(session: Session):
    """Seed 8 incidents in various states."""
    existing = session.execute(select(func.count()).select_from(Incident)).scalar()
    if existing > 0:
        print(f"  ⏭️  Incidents already seeded ({existing})")
        return

    depots = session.execute(select(Depot)).scalars().all()
    drivers = session.execute(select(User).where(User.role == "driver")).scalars().all()
    managers = session.execute(select(User).where(User.role == "depot_manager")).scalars().all()
    vehicles = session.execute(select(Vehicle)).scalars().all()

    incidents_data = [
        ("breakdown", "P1", "open", "Engine failure on NH-24 near Ghaziabad flyover. Bus stranded."),
        ("accident", "P1", "acknowledged", "Minor collision at Sector 18 roundabout. No injuries reported."),
        ("breakdown", "P2", "in_progress", "AC unit malfunctioning. Passengers complaining of heat."),
        ("complaint", "P2", "open", "Driver was reported driving recklessly near school zone."),
        ("complaint", "P3", "resolved", "Passenger complaint about dirty seats on morning route."),
        ("breakdown", "P2", "resolved", "Flat tire replaced at Vaishali depot. Bus back in service."),
        ("other", "P3", "open", "Route signage missing at Botanical Garden stop."),
        ("accident", "P1", "in_progress", "Bus hit a divider near Sarai Kale Khan. Damage assessment ongoing."),
    ]

    for inc_type, severity, status, desc in incidents_data:
        driver = random.choice(drivers)
        depot = next((d for d in depots if d.id == driver.depot_id), random.choice(depots))
        vehicle = random.choice([v for v in vehicles if v.depot_id == depot.id] or vehicles)

        incident = Incident(
            type=inc_type, severity=severity, status=status,
            raised_by=driver.id, depot_id=depot.id,
            vehicle_id=vehicle.id, description=desc,
            created_at=datetime.now(timezone.utc) - timedelta(hours=random.randint(1, 48)),
        )
        if status in ("resolved", "closed"):
            incident.resolved_at = datetime.now(timezone.utc) - timedelta(hours=random.randint(0, 12))
        if managers:
            incident.assigned_to = random.choice(managers).id

        session.add(incident)
        session.flush()

        # Add initial event
        session.add(IncidentEvent(
            incident_id=incident.id, actor_id=driver.id,
            from_status=None, to_status="open", note="Incident raised",
        ))

        # Add subsequent events based on status
        statuses_chain = {
            "acknowledged": ["acknowledged"],
            "in_progress": ["acknowledged", "in_progress"],
            "resolved": ["acknowledged", "in_progress", "resolved"],
            "closed": ["acknowledged", "in_progress", "resolved", "closed"],
        }
        chain = statuses_chain.get(status, [])
        prev = "open"
        for s in chain:
            actor = random.choice(managers) if managers else driver
            session.add(IncidentEvent(
                incident_id=incident.id, actor_id=actor.id,
                from_status=prev, to_status=s,
                note=f"Status changed to {s}",
            ))
            prev = s

    session.commit()
    print(f"  ✅ Incidents seeded: {len(incidents_data)}")


def seed_notices(session: Session):
    """Seed 3 notices."""
    existing = session.execute(select(func.count()).select_from(Notice)).scalar()
    if existing > 0:
        print(f"  ⏭️  Notices already seeded ({existing})")
        return

    admins = session.execute(select(User).where(User.role == "admin")).scalars().all()
    drivers = session.execute(select(User).where(User.role == "driver")).scalars().all()
    admin = admins[0] if admins else None
    if not admin:
        print("  ⚠️  No admin user for notices")
        return

    # Notice 1: General announcement (some drivers have read)
    n1 = Notice(
        title="🚌 New Safety Guidelines Effective Immediately",
        body="All drivers must complete the updated safety checklist before starting their shift. "
             "The checklist is available in the depot office. Key changes include:\n\n"
             "1. Pre-trip brake inspection now mandatory\n"
             "2. Mirror adjustment verification required\n"
             "3. Emergency exit check added to daily routine\n\n"
             "Non-compliance will result in duty reassignment.",
        audience_json='{"target": "role", "role": "driver"}',
        created_by=admin.id,
        require_ack=1,
    )
    session.add(n1)
    session.flush()

    # Mark some drivers as having read it
    for driver in drivers[:20]:
        session.add(NoticeRead(
            notice_id=n1.id, user_id=driver.id,
            read_at=datetime.now(timezone.utc) - timedelta(hours=random.randint(1, 24)),
        ))

    # Notice 2: Depot-specific (unread)
    depots = session.execute(select(Depot)).scalars().all()
    n2 = Notice(
        title="📋 Maintenance Schedule Update - Noida Depot",
        body="The regular maintenance schedule for Noida Sector 37 depot has been updated. "
             "All vehicles with registration numbers starting with UP-XX will undergo inspection "
             "next Monday through Wednesday. Affected drivers will receive revised duty assignments.",
        audience_json=json.dumps({"target": "depot", "depot_id": depots[0].id}),
        created_by=admin.id,
        require_ack=0,
    )
    session.add(n2)

    # Notice 3: All staff (with ack required)
    n3 = Notice(
        title="🎉 Independence Day Holiday Schedule",
        body="Please note the modified schedule for August 15th. "
             "All buses will operate on Sunday schedule. "
             "Report to your respective depots 30 minutes early for flag hoisting ceremony. "
             "Refreshments will be provided.",
        audience_json='{"target": "all"}',
        created_by=admin.id,
        require_ack=1,
    )
    session.add(n3)
    session.flush()

    # A few reads on notice 3
    for driver in drivers[:5]:
        session.add(NoticeRead(
            notice_id=n3.id, user_id=driver.id,
            read_at=datetime.now(timezone.utc) - timedelta(hours=random.randint(1, 12)),
        ))

    session.commit()
    print(f"  ✅ Notices seeded: 3")


def main():
    print("\n🌱 NCRTC BMS — Seeding Database...\n")

    with Session(engine) as session:
        seed_depots(session)
        seed_vehicles(session)
        seed_users(session)
        seed_stops(session)
        seed_routes(session)
        seed_duties(session)
        seed_gps_history(session)
        seed_incidents(session)
        seed_notices(session)

    print("\n✅ Seeding complete!\n")
    print("Demo credentials (all use password 'password'):")
    print("  Admin:           admin1")
    print("  Control Operator: control1")
    print("  Depot Manager:   manager_nda37")
    print("  Driver:          driver1")
    print()


if __name__ == "__main__":
    main()
