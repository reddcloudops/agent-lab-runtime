from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    # Paths
    memory_dir: Path = Path("/app/memory")
    logs_dir: Path = Path("/app/logs")
    
    # API Keys
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    
    # Model Provider
    model_provider: str = "anthropic"  # anthropic, openai, gemini, local
    model_name: str = "claude-3-5-sonnet-20241022"
    
    # Agent Config
    agent_name: str = "Jarvis"
    max_tokens: int = 4096
    temperature: float = 0.7
    
    # Telegram Config
    telegram_bot_token: str = ""
    telegram_enabled: bool = False
    telegram_polling: bool = True
    
    class Config:
        env_file = "/opt/agent-lab/config/.env"
        case_sensitive = False


settings = Settings()
