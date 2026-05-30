"""
NCRTC BMS — FastAPI Application Entry Point
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api import auth, depots, vehicles, users, routes, duties, gps, incidents, notices


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    print("[START] NCRTC BMS starting up...")
    yield
    print("[STOP] NCRTC BMS shutting down...")


app = FastAPI(
    title="NCRTC BMS",
    description="Fleet management for NCRTC feeder bus network — AVLS, Scheduling, IMS, CMS",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(depots.router, prefix="/api/depots", tags=["Depots"])
app.include_router(vehicles.router, prefix="/api/vehicles", tags=["Vehicles"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(routes.router, prefix="/api/routes", tags=["Routes"])
app.include_router(duties.router, prefix="/api/duties", tags=["Duties"])
app.include_router(gps.router, prefix="/api/gps", tags=["AVLS / GPS"])
app.include_router(incidents.router, prefix="/api/incidents", tags=["Incidents"])
app.include_router(notices.router, prefix="/api/notices", tags=["Notices / CMS"])


@app.get("/api/health", tags=["Health"])
async def health_check():
    return {"status": "ok", "service": "NCRTC BMS"}
