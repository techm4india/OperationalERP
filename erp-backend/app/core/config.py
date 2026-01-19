"""
Core Configuration - Production Settings
Environment-based configuration using Pydantic Settings
"""
from typing import List
from pydantic import Field, validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    All sensitive data must be in .env file, never hardcoded
    """
    
    # Application
    APP_NAME: str = "Operational ERP"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = Field(default="production", description="Environment: development, staging, production")
    DEBUG: bool = False
    
    # API
    API_V1_PREFIX: str = "/api/v1"
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000"]
    
    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v):
        if isinstance(v, str):
            return [i.strip() for i in v.split(",")]
        return v
    
    # Database
    DATABASE_URL: str
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10
    DB_POOL_RECYCLE: int = 3600
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Tally Integration
    TALLY_BASE_URL: str = "http://localhost:9000"
    TALLY_SYNC_ENABLED: bool = True
    TALLY_RETRY_ATTEMPTS: int = 3
    TALLY_RETRY_DELAY_SECONDS: int = 300
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/erp.log"
    
    # Company
    COMPANY_NAME: str = "V H Agro Foods Pvt Ltd"
    COMPANY_CODE: str = "VHAGRO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
