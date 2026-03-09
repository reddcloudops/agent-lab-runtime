from pathlib import Path
from datetime import datetime
from typing import Optional
from .config import settings
from .logger import logger


class MemoryManager:
    """Manages Jarvis's structured markdown memory."""
    
    def __init__(self):
        self.memory_dir = settings.memory_dir
        self._ensure_structure()
        logger.info(f"Memory manager initialized at {self.memory_dir}")
    
    def _ensure_structure(self):
        """Create memory directory structure if missing."""
        dirs = [
            self.memory_dir,
            self.memory_dir / "sessions",
            self.memory_dir / "projects",
            self.memory_dir / "summaries",
        ]
        for dir_path in dirs:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        # Create core memory files if missing
        core_files = {
            "projects/agent-lab.md": "# Agent Lab Project\n\n## Overview\nPersonal AI agent infrastructure.\n",
            "decisions.md": "# Decisions\n\n",
            "next-actions.md": "# Next Actions\n\n",
            "inbox.md": "# Inbox\n\n",
        }
        
        for file_path, default_content in core_files.items():
            full_path = self.memory_dir / file_path
            if not full_path.exists():
                full_path.write_text(default_content)
                logger.info(f"Created core memory file: {file_path}")
    
    def load(self, path: str) -> str:
        """Load content from a memory file."""
        file_path = self.memory_dir / path
        if file_path.exists():
            return file_path.read_text()
        return ""
    
    def save(self, path: str, content: str):
        """Save content to a memory file."""
        file_path = self.memory_dir / path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content)
        logger.info(f"Saved memory: {path}")
    
    def append(self, path: str, content: str):
        """Append content to a memory file."""
        existing = self.load(path)
        self.save(path, existing + "\n" + content)
    
    def load_context(self) -> str:
        """Load core memory context for Jarvis."""
        context_parts = [
            "# Core Memory Context\n",
            "## Agent Lab Project",
            self.load("projects/agent-lab.md"),
            "\n## Recent Decisions",
            self.load("decisions.md"),
            "\n## Next Actions",
            self.load("next-actions.md"),
            "\n## Inbox",
            self.load("inbox.md"),
        ]
        return "\n".join(context_parts)


memory = MemoryManager()
