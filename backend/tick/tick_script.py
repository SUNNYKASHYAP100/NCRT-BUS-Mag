"""
Tick Script for AVLS
Simulates live GPS pings for vehicles that have duties today.
Runs continuously in the background and inserts into gps_ping table every 5-10 seconds.
"""
import os
import sys
import time
import random
import math
from datetime import datetime, date, timezone, time as dt_time

from sqlalchemy import create_engine, select, and_
from sqlalchemy.orm import Session

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.duty import Duty
from app.models.vehicle import Vehicle
from app.models.route_stop import RouteStop
from app.models.stop import Stop
from app.models.gps_ping import GpsPing
from app.config import settings

DATABASE_URL = settings.database_url_sync

# How often to generate pings (seconds)
TICK_INTERVAL = 5

def get_distance(lat1, lon1, lat2, lon2):
    """Calculate distance in meters between two lat/lng points using Haversine."""
    R = 6371e3
    phi1 = lat1 * math.pi/180
    phi2 = lat2 * math.pi/180
    delta_phi = (lat2-lat1) * math.pi/180
    delta_lambda = (lon2-lon1) * math.pi/180

    a = math.sin(delta_phi/2) * math.sin(delta_phi/2) + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(delta_lambda/2) * math.sin(delta_lambda/2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def move_towards(lat1, lon1, lat2, lon2, distance_m):
    """Move from (lat1, lon1) towards (lat2, lon2) by distance_m meters."""
    total_dist = get_distance(lat1, lon1, lat2, lon2)
    if total_dist <= distance_m or total_dist == 0:
        return lat2, lon2 # reached
    
    ratio = distance_m / total_dist
    new_lat = lat1 + (lat2 - lat1) * ratio
    new_lon = lon1 + (lon2 - lon1) * ratio
    return new_lat, new_lon

def run_tick():
    print(f"[{datetime.now().isoformat()}] Starting Tick Script...")
    engine = create_engine(DATABASE_URL)
    
    # Keep track of where each active vehicle is on its route
    # {vehicle_id: {"route_id": int, "target_stop_idx": int, "lat": float, "lng": float, "stops": [(lat, lng)]}}
    active_vehicles = {}
    
    while True:
        try:
            with Session(engine) as session:
                today = date.today()
                now_time = datetime.now().time()
                
                # Find all published/acknowledged duties for today where current time is within start/end
                duties = session.execute(
                    select(Duty).where(
                        and_(
                            Duty.date == today,
                            Duty.status.in_(["published", "acknowledged"]),
                            # Duty.start_time <= now_time,  # Simplified for demo so they all move
                            # Duty.end_time >= now_time
                        )
                    )
                ).scalars().all()
                
                valid_vehicle_ids = set()
                
                for duty in duties:
                    vid = duty.vehicle_id
                    valid_vehicle_ids.add(vid)
                    
                    if vid not in active_vehicles or active_vehicles[vid]["route_id"] != duty.route_id:
                        # Initialize or re-initialize this vehicle
                        # Get route stops
                        route_stops = session.execute(
                            select(Stop)
                            .join(RouteStop, Stop.id == RouteStop.stop_id)
                            .where(RouteStop.route_id == duty.route_id)
                            .order_by(RouteStop.sequence)
                        ).scalars().all()
                        
                        if not route_stops:
                            continue
                            
                        stops_coords = [(s.lat, s.lng) for s in route_stops]
                        
                        # Check last ping to see if we can resume, otherwise start at stop 0
                        last_ping = session.execute(
                            select(GpsPing).where(GpsPing.vehicle_id == vid).order_by(GpsPing.ts.desc()).limit(1)
                        ).scalar_one_or_none()
                        
                        start_lat, start_lng = stops_coords[0]
                        target_idx = 1 if len(stops_coords) > 1 else 0
                        
                        if last_ping:
                            # Start from last known ping
                            start_lat, start_lng = last_ping.lat, last_ping.lng
                            
                            # Find nearest next stop... (simplification: just aim for stop 1 or reset to 0)
                            # To keep it simple, we'll just let it figure it out or restart if it changed route
                        
                        active_vehicles[vid] = {
                            "route_id": duty.route_id,
                            "target_stop_idx": target_idx,
                            "lat": start_lat,
                            "lng": start_lng,
                            "stops": stops_coords,
                            "speed_kmh": random.uniform(20, 50)
                        }
                
                # Clean up vehicles no longer active
                for vid in list(active_vehicles.keys()):
                    if vid not in valid_vehicle_ids:
                        del active_vehicles[vid]
                        
                # Generate new ping for each active vehicle
                pings_to_add = []
                for vid, vdata in active_vehicles.items():
                    stops = vdata["stops"]
                    target_idx = vdata["target_stop_idx"]
                    
                    if not stops:
                        continue
                        
                    target_lat, target_lng = stops[target_idx]
                    
                    # Add some randomness to speed
                    vdata["speed_kmh"] = max(10, min(60, vdata["speed_kmh"] + random.uniform(-5, 5)))
                    
                    # Convert speed km/h to meters per tick
                    distance_m = (vdata["speed_kmh"] * 1000 / 3600) * TICK_INTERVAL
                    
                    new_lat, new_lng = move_towards(vdata["lat"], vdata["lng"], target_lat, target_lng, distance_m)
                    
                    # Did we reach the target stop?
                    if new_lat == target_lat and new_lng == target_lng:
                        target_idx += 1
                        if target_idx >= len(stops):
                            target_idx = 0 # loop the route for demo purposes
                        vdata["target_stop_idx"] = target_idx
                        # Wait at stop for a bit by slowing down next tick
                        vdata["speed_kmh"] = 0
                        
                    vdata["lat"] = new_lat
                    vdata["lng"] = new_lng
                    
                    # Add jitter to coords for realism (GPS drift)
                    jitter_lat = new_lat + random.uniform(-0.0001, 0.0001)
                    jitter_lng = new_lng + random.uniform(-0.0001, 0.0001)
                    
                    pings_to_add.append(
                        GpsPing(
                            vehicle_id=vid,
                            ts=datetime.now(timezone.utc),
                            lat=round(jitter_lat, 6),
                            lng=round(jitter_lng, 6),
                            speed_kmh=round(vdata["speed_kmh"], 1),
                            ignition_on=True
                        )
                    )
                
                if pings_to_add:
                    session.add_all(pings_to_add)
                    session.commit()
                    print(f"[{datetime.now().time()}] Inserted {len(pings_to_add)} pings")
                    
        except Exception as e:
            print(f"Tick script error: {e}")
            
        time.sleep(TICK_INTERVAL)

if __name__ == "__main__":
    run_tick()
