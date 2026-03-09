from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from datetime import datetime
from .router import router
from .memory_manager import memory
from .logger import logger
from .config import settings

app = FastAPI(title="Jarvis", version="1.0.0")

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Include API router
app.include_router(router, prefix="/api")


@app.on_event("startup")
async def startup_event():
    """Initialize Jarvis on startup."""
    logger.info("=" * 60)
    logger.info(f"{settings.agent_name} starting up...")
    logger.info(f"Memory directory: {settings.memory_dir}")
    logger.info(f"Logs directory: {settings.logs_dir}")
    logger.info(f"Model provider: {settings.model_provider}")
    logger.info(f"Model: {settings.model_name}")
    logger.info("=" * 60)


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "agent": settings.agent_name,
        "provider": settings.model_provider,
        "timestamp": datetime.now().isoformat(),
    }


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Serve the main UI."""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "agent_name": settings.agent_name
    })
