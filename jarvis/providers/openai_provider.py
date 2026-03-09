from typing import List, Dict
from .base import BaseProvider
from ..config import settings
from ..logger import logger


class OpenAIProvider(BaseProvider):
    """OpenAI provider (placeholder for future implementation)."""
    
    def __init__(self):
        logger.info("OpenAI provider initialized (not implemented)")
    
    def generate(self, messages: List[Dict[str, str]], max_tokens: int, temperature: float) -> str:
        raise NotImplementedError("OpenAI provider not yet implemented")
    
    def get_provider_name(self) -> str:
        return "openai"
