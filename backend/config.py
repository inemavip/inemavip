"""
Configuration management for Telegram AI Memory System
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # OpenAI Configuration
    openai_api_key: str = Field(..., env='OPENAI_API_KEY')
    anthropic_api_key: str = Field(default="", env='ANTHROPIC_API_KEY') # Optional, for Claude
    openai_model: str = Field(default='o1-mini', env='OPENAI_MODEL')
    openai_embedding_model: str = Field(default='text-embedding-3-small', env='OPENAI_EMBEDDING_MODEL')
    
    # Telegram Configuration
    telegram_api_id: int = Field(..., env='TELEGRAM_API_ID')
    telegram_api_hash: str = Field(..., env='TELEGRAM_API_HASH')
    telegram_phone: str = Field(..., env='TELEGRAM_PHONE')
    telegram_session_name: str = Field(default='telegram_ai_session', env='TELEGRAM_SESSION_NAME')
    
    # PostgreSQL Configuration
    database_url: str = Field(..., env='DATABASE_URL')
    
    # Qdrant Configuration
    qdrant_host: str = Field(default='localhost', env='QDRANT_HOST')
    qdrant_port: int = Field(default=6333, env='QDRANT_PORT')
    qdrant_collection: str = Field(default='knowledge_embeddings', env='QDRANT_COLLECTION')
    
    # Application Configuration
    log_level: str = Field(default='INFO', env='LOG_LEVEL')
    environment: str = Field(default='development', env='ENVIRONMENT')
    
    # API Server
    api_host: str = Field(default='0.0.0.0', env='API_HOST')
    api_port: int = Field(default=8000, env='API_PORT')
    api_reload: bool = Field(default=True, env='API_RELOAD')
    
    # Processing Settings
    max_batch_size: int = Field(default=50, env='MAX_BATCH_SIZE')
    sync_interval_minutes: int = Field(default=5, env='SYNC_INTERVAL_MINUTES')
    
    class Config:
        env_file = '.env'
        env_file_encoding = 'utf-8'
        case_sensitive = False


# Global settings instance
settings = Settings()
