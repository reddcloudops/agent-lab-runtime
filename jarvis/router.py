from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
from .memory_manager import memory
from .chat_service import chat_service
from .logger import logger

router = APIRouter()


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    timestamp: str


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat with Jarvis via API.
    Uses shared chat service.
    """
    logger.info(f"API chat request: {request.message[:50]}...")
    
    try:
        response_text = await chat_service.process_message(request.message, user_id="api")
        
        return ChatResponse(
            response=response_text,
            timestamp=datetime.now().isoformat()
        )
    
    except Exception as e:
        logger.error(f"API chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/memory")
async def get_memory():
    """Get core memory files."""
    return {
        "decisions": memory.load("decisions.md"),
        "next_actions": memory.load("next-actions.md"),
        "inbox": memory.load("inbox.md"),
        "agent_lab_project": memory.load("projects/agent-lab.md"),
    }
