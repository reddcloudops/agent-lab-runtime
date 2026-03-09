from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime
from .config import settings
from .logger import logger
from .memory import memory

app = FastAPI(title="Agent Lab", version="1.0.0")


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


class ChatResponse(BaseModel):
    response: str
    session_id: str
    timestamp: str


@app.on_event("startup")
async def startup_event():
    logger.info("Agent Lab starting up...")
    logger.info(f"Memory directory: {settings.memory_dir}")
    logger.info(f"Logs directory: {settings.logs_dir}")


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "memory_keys": len(memory.list_keys())
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Simple chat endpoint that stores conversation in memory.
    Replace this with your actual agent logic.
    """
    logger.info(f"Chat request from session: {request.session_id}")
    
    # Load conversation history
    history = memory.load(f"session_{request.session_id}") or ""
    
    # Simple echo response (replace with your agent logic)
    response_text = f"Echo: {request.message}"
    
    # Append to conversation history
    memory.append(
        f"session_{request.session_id}",
        f"**User:** {request.message}\n\n**Agent:** {response_text}"
    )
    
    return ChatResponse(
        response=response_text,
        session_id=request.session_id,
        timestamp=datetime.now().isoformat()
    )


@app.get("/memory/{key}")
async def get_memory(key: str):
    """Retrieve memory by key."""
    content = memory.load(key)
    if content is None:
        raise HTTPException(status_code=404, detail="Memory not found")
    return {"key": key, "content": content}


@app.get("/memory")
async def list_memory():
    """List all memory keys."""
    return {"keys": memory.list_keys()}
