from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.database import create_tables, init_mongodb_indexes, health_check, mongo_client, mongo_db, get_db
from app.core.gps_poller import GPSPoller
from app.api.routers.auth import router as auth_router
from app.api.routers.admin import router as admin_router
from app.api.routers.rbac import router as rbac_router
from app.api.routers.vehicles import router as vehicles_router
from app.api.routers.bookings import router as bookings_router
from app.api.routers.payments import router as payments_router
from app.api.routers.users import router as users_router
from app.api.routers.documents import router as documents_router
from app.api.routers.loyalty import router as loyalty_router
from app.api.routers.offers import router as offers_router
from app.api.routers.settings import router as settings_router
from app.api.routers.support import router as support_router
from app.api.routers.reviews import router as reviews_router
from app.api.routers.backup import router as backup_router
from app.api.routers.gps import router as gps_router
import logging
from app.api.routers import notifications
from app.websocket.router import router as ws_router

from app.ai.router import router as chat_router

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Global GPS poller instance
gps_poller = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global gps_poller
    
    print("\n" + "="*60)
    print(f"Starting {settings.APP_NAME}")
    print("="*60)
    
    create_tables()
    print("PostgreSQL tables created/verified")
    
    app.state.mongodb_client = mongo_client
    app.state.mongodb_db = mongo_db
    await init_mongodb_indexes()
    print("MongoDB indexes created/verified")
    
    health = await health_check()
    if health["postgres"] != "healthy" or health["mongodb"] != "healthy":
        raise RuntimeError(f"Database connection failure: {health}")
    print(f"Database health check: PostgreSQL={health['postgres']}, MongoDB={health['mongodb']}")
    
    gps_poller = GPSPoller(mongo_db, get_db)
    gps_poller.set_interval(10)  
    await gps_poller.start()
    
    print("="*60)
    print(f"{settings.APP_NAME} started successfully!")
    print(f"GPS Poller is active - polling every {gps_poller.poll_interval} seconds")
    print(f"API Documentation: /api/docs")
    print("="*60 + "\n")
    
    yield
    
    print("\n" + "="*60)
    print(f"Shutting down {settings.APP_NAME}")
    print("="*60)
    
    if gps_poller:
        await gps_poller.stop()
        print("GPS Poller stopped")
    
    mongo_client.close()
    print("MongoDB connection closed")
    
    print(f"{settings.APP_NAME} shutdown complete")
    print("="*60 + "\n")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    description="Car rental system with complete features including real-time GPS tracking",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/openapi.json"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",
        "http://127.0.0.1:4200",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000", 
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

app.include_router(chat_router, prefix="/ai", tags=["AI Chatbot"])

app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(admin_router, prefix="/admin", tags=["Admin Management"])
app.include_router(rbac_router, prefix="/rbac", tags=["Access Control"])
app.include_router(vehicles_router, prefix="/vehicles", tags=["Vehicle Management"])
app.include_router(bookings_router, prefix="/bookings", tags=["Booking Management"])
app.include_router(payments_router, prefix="/payments", tags=["Payment Processing"])
app.include_router(users_router, prefix="/users", tags=["User Management"])
app.include_router(documents_router, prefix="/documents", tags=["Document Management"])
app.include_router(loyalty_router, prefix="/loyalty", tags=["Loyalty & Referrals"])
app.include_router(offers_router, prefix="/offers", tags=["Offers & Promotions"])
app.include_router(reviews_router, prefix="/reviews", tags=["Reviews"])
app.include_router(support_router, prefix="/support", tags=["Support Tickets"])
app.include_router(backup_router, prefix="/backups", tags=["Backup & Restore"])
app.include_router(gps_router, prefix="/gps", tags=["GPS Tracking"])  
app.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
app.include_router(settings_router, prefix="/settings", tags=["Company Settings"])
app.include_router(ws_router, tags=["WebSocket"])


@app.get("/", tags=["Root"])
def root():
    """API root endpoint"""
    return {
        "name": settings.APP_NAME,
        "version": settings.VERSION,
        "status": "running",
        "gps_poller": {
            "running": gps_poller.is_running if gps_poller else False,
            "interval_seconds": gps_poller.poll_interval if gps_poller else None,
            "total_syncs": gps_poller.total_syncs if gps_poller else 0,
            "total_processed": gps_poller.total_processed if gps_poller else 0
        },
        "docs": "/api/docs",
        "health": "/health"
    }


@app.get("/health", tags=["Health"])
async def health_endpoint():
    """Health check endpoint"""
    db_health = await health_check()
    
    poller_health = {
        "gps_poller": {
            "status": "running" if (gps_poller and gps_poller.is_running) else "stopped",
            "stats": gps_poller.get_stats() if gps_poller else {}
        }
    }
    
    return {
        **db_health,
        **poller_health
    }
