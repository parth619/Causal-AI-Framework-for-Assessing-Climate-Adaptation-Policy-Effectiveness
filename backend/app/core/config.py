"""
CAFE-MH Backend Configuration Settings
"""

from typing import List, Union
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
import os

class Settings(BaseSettings):
    PROJECT_NAME: str = "CAFE-MH: Causal AI Framework for Flood Adaptation in Maharashtra"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "sqlite:///./cafe_mh.db"
    
    # Security
    SECRET_KEY: str = "cafe-mh-development-secret-key-change-in-production-min-32-chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 hours
    
    # CORS
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173"
    
    # Paths
    DATA_DIR: str = "data"
    REPORTS_DIR: str = "reports"
    
    # Causal Modeling Defaults
    DEFAULT_RANDOM_SEED: int = 42
    CROSS_FITTING_FOLDS: int = 5
    N_BOOTSTRAP_SAMPLES: int = 200
    
    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
