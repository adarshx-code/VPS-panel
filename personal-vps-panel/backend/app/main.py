from fastapi import FastAPI, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import select, Session
from contextlib import asynccontextmanager
import os

from app.database import create_db_and_tables, engine, get_session
from app.models.user import User
from app.core.security import get_password_hash
from app.core.config import settings
from app.api import auth, servers, system, websockets, files
import asyncio
from app.websocket.manager import manager
import app.services.system_stats as psutil
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from secure import Secure

limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])

secure_headers = Secure.with_default_headers()

async def broadcast_stats_task():
    while True:
        try:
            mem = psutil.virtual_memory()
            cpu = psutil.cpu_percent()
            await manager.broadcast_system_stats({
                "cpu_percent": cpu,
                "ram_percent": mem.percent,
                "ram_used": mem.used,
                "ram_total": mem.total
            })
        except Exception:
            pass
        await asyncio.sleep(2)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    create_db_and_tables()
    
    # Initialize default admin user if not exists
    with Session(engine) as session:
        user = session.exec(select(User).where(User.username == settings.ADMIN_USERNAME)).first()
        if not user:
            hashed = get_password_hash(settings.ADMIN_PASSWORD)
            new_user = User(username=settings.ADMIN_USERNAME, hashed_password=hashed)
            session.add(new_user)
            session.commit()
            
    # Start stats broadcaster
    asyncio.create_task(broadcast_stats_task())
    
    yield
    # Shutdown
    pass

app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.middleware("http")
async def set_secure_headers(request, call_next):
    response = await call_next(request)
    secure_headers.framework.fastapi(response)
    return response

# Allow CORS only from configured origins
allowed_origins = [origin.strip() for origin in settings.ALLOWED_ORIGINS.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(servers.router, prefix="/api/servers", tags=["servers"])
app.include_router(system.router, prefix="/api/system", tags=["system"])
app.include_router(websockets.router, prefix="/ws", tags=["websockets"])
app.include_router(files.router, prefix="/api/files", tags=["files"])

# Mount static frontend
frontend_out = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "out")
if os.path.exists(frontend_out):
    app.mount("/", StaticFiles(directory=frontend_out, html=True), name="frontend")
