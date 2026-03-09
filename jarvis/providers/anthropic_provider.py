from typing import List, Dict
import anthropic
from .base import BaseProvider
from ..config import settings
from ..logger import logger


class AnthropicProvider(BaseProvider):
    """Anthropic Claude provider."""
    
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.model = settings.model_name
        logger.info(f"Initialized Anthropic provider with model: {self.model}")
    
    def generate(self, messages: List[Dict[str, str]], max_tokens: int, temperature: float) -> str:
        """Generate a response using Claude."""
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=messages
            )
            return response.content[0].text
        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            raise
    
    def get_provider_name(self) -> str:
        return "anthropic"
