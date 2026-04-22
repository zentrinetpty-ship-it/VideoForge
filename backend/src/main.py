"""Main FastAPI application."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from redis.asyncio import Redis

from src.api import auth, projects, scripts, characters, assets, timeline, exports, health
from src.core.config import settings
from src.core.database import engine, init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    await init_db()
    app.state.redis = Redis.from_url(settings.REDIS_URL)
    
    yield
    
    # Shutdown
    await engine.dispose()
    await app.state.redis.close()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered video creation platform API",
    lifespan=lifespan,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router)
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(projects.router, prefix="/api/projects", tags=["projects"])
app.include_router(scripts.router, prefix="/api/scripts", tags=["scripts"])
app.include_router(characters.router, prefix="/api/characters", tags=["characters"])
app.include_router(assets.router, prefix="/api/assets", tags=["assets"])
app.include_router(timeline.router, prefix="/api/timeline", tags=["timeline"])
app.include_router(exports.router, prefix="/api/exports", tags=["exports"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
    }


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


def main():
    """Main entry point."""
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host=settings.BACKEND_HOST,
        port=settings.BACKEND_PORT,
        reload=settings.DEBUG,
        workers=settings.BACKEND_WORKERS if not settings.DEBUG else 1,
    )


if __name__ == "__main__":
    main()
