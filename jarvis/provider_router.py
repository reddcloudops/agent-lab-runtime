from .providers.base import BaseProvider
from .providers.anthropic_provider import AnthropicProvider
from .providers.openai_provider import OpenAIProvider
from .config import settings
from .logger import logger


class ProviderRouter:
    """Routes requests to the configured LLM provider."""
    
    def __init__(self):
        self.provider = self._initialize_provider()
        logger.info(f"Provider router initialized with: {self.provider.get_provider_name()}")
    
    def _initialize_provider(self) -> BaseProvider:
        """Initialize the configured provider."""
        provider_name = settings.model_provider.lower()
        
        if provider_name == "anthropic":
            return AnthropicProvider()
        elif provider_name == "openai":
            return OpenAIProvider()
        else:
            raise ValueError(f"Unsupported provider: {provider_name}")
    
    def generate(self, messages: list, max_tokens: int = None, temperature: float = None) -> str:
        """Generate a response using the configured provider."""
        max_tokens = max_tokens or settings.max_tokens
        temperature = temperature or settings.temperature
        return self.provider.generate(messages, max_tokens, temperature)


provider_router = ProviderRouter()
