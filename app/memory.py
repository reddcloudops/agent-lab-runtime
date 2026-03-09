from pathlib import Path
from datetime import datetime
from typing import Optional
from .config import settings
from .logger import logger


class MemoryStore:
    """Simple markdown-based memory storage."""
    
    def __init__(self):
        self.memory_dir = settings.memory_dir
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Memory store initialized at {self.memory_dir}")
    
    def save(self, key: str, content: str) -> None:
        """Save content to a markdown file."""
        file_path = self.memory_dir / f"{key}.md"
        file_path.write_text(content)
        logger.info(f"Saved memory: {key}")
    
    def load(self, key: str) -> Optional[str]:
        """Load content from a markdown file."""
        file_path = self.memory_dir / f"{key}.md"
        if file_path.exists():
            logger.info(f"Loaded memory: {key}")
            return file_path.read_text()
        logger.warning(f"Memory not found: {key}")
        return None
    
    def append(self, key: str, content: str) -> None:
        """Append content to a markdown file."""
        existing = self.load(key) or ""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        new_content = f"{existing}\n\n---\n**{timestamp}**\n\n{content}"
        self.save(key, new_content)
        logger.info(f"Appended to memory: {key}")
    
    def list_keys(self) -> list[str]:
        """List all memory keys."""
        return [f.stem for f in self.memory_dir.glob("*.md")]


memory = MemoryStore()
