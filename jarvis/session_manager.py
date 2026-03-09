from pathlib import Path
from datetime import datetime
from .config import settings
from .logger import logger


class SessionManager:
    """Manages conversation sessions."""
    
    def __init__(self):
        self.sessions_dir = settings.memory_dir / "sessions"
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
    
    def get_today_session_path(self) -> Path:
        """Get path for today's session file."""
        date_str = datetime.now().strftime("%Y-%m-%d")
        return self.sessions_dir / f"{date_str}-session.md"
    
    def append_exchange(self, user_message: str, assistant_response: str):
        """Append a conversation exchange to today's session."""
        session_file = self.get_today_session_path()
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        entry = f"""
---
**{timestamp}**

**User:** {user_message}

**Jarvis:** {assistant_response}
"""
        
        with open(session_file, "a") as f:
            f.write(entry)
        
        logger.info(f"Appended exchange to {session_file.name}")
    
    def load_today_session(self) -> str:
        """Load today's session history."""
        session_file = self.get_today_session_path()
        if session_file.exists():
            return session_file.read_text()
        return ""


session_manager = SessionManager()
