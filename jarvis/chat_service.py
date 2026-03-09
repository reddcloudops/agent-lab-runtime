from typing import Optional
from .memory_manager import memory
from .session_manager import session_manager
from .provider_router import provider_router
from .logger import logger
from .config import settings


class ChatService:
    """
    Shared chat service used by both FastAPI and Telegram.
    Handles the core Jarvis logic: load memory, call LLM, save session.
    """
    
    async def process_message(self, user_message: str, user_id: Optional[str] = None) -> str:
        """
        Process a user message and return Jarvis's response.
        
        Args:
            user_message: The user's message
            user_id: Optional user identifier (for logging)
        
        Returns:
            Jarvis's response text
        """
        logger.info(f"Processing message from {user_id or 'unknown'}: {user_message[:50]}...")
        
        try:
            # Load memory context
            memory_context = memory.load_context()
            
            # Load today's session
            session_history = session_manager.load_today_session()
            
            # Build system message with context
            system_message = f"""You are {settings.agent_name}, a personal AI assistant.

You help with planning, architecture decisions, and system coordination.

Here is your persistent memory:

{memory_context}

Recent session history:
{session_history[-2000:] if session_history else "No prior conversation today."}

Respond helpfully and concisely."""
            
            # Build messages for LLM
            messages = [
                {"role": "user", "content": system_message + "\n\nUser: " + user_message}
            ]
            
            # Generate response
            response_text = provider_router.generate(messages)
            
            # Save to session
            session_manager.append_exchange(user_message, response_text)
            
            logger.info(f"Response generated successfully for {user_id or 'unknown'}")
            
            return response_text
            
        except Exception as e:
            logger.error(f"Chat service error: {e}")
            return f"I encountered an error: {str(e)}"


chat_service = ChatService()
