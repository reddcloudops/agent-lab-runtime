from pydantic_settings import BaseSettings
from pathlib import Path
import boto3
import os


def get_ssm_parameter(name: str, default: str = "") -> str:
    """Get parameter from AWS SSM Parameter Store."""
    try:
        ssm = boto3.client('ssm', region_name=os.getenv('AWS_REGION', 'us-east-1'))
        response = ssm.get_parameter(Name=name, WithDecryption=True)
        return response['Parameter']['Value']
    except Exception as e:
        print(f"Warning: Could not fetch SSM parameter {name}: {e}")
        return default


class Settings(BaseSettings):
    # Paths
    memory_dir: Path = Path("/app/memory")
    logs_dir: Path = Path("/app/logs")
    
    # API Keys - Try SSM first, fall back to env vars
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
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Try to load secrets from SSM if not set in env
        if not self.anthropic_api_key:
            self.anthropic_api_key = get_ssm_parameter("/agent-lab/anthropic-api-key")
        
        if not self.telegram_bot_token:
            self.telegram_bot_token = get_ssm_parameter("/agent-lab/telegram-bot-token")


settings = Settings()
