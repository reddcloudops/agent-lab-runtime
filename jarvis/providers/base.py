from abc import ABC, abstractmethod
from typing import List, Dict


class BaseProvider(ABC):
    """Base class for LLM providers."""
    
    @abstractmethod
    def generate(self, messages: List[Dict[str, str]], max_tokens: int, temperature: float) -> str:
        """Generate a response from the model."""
        pass
    
    @abstractmethod
    def get_provider_name(self) -> str:
        """Return the provider name."""
        pass
