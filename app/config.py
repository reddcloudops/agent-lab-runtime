from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    # Paths
    memory_dir: Path = Path("/app/memory")
    logs_dir: Path = Path("/app/logs")
    
    # API
    api_key: str = ""
    
    class Config:
        env_file = "/opt/agent-lab/config/.env"
        case_sensitive = False


settings = Settings()
