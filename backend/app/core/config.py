import json
import os
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "ExoVision AI Backend"
    API_V1_STR: str = "/api/v1"
    
    PORT: int = 8000
    HOST: str = "0.0.0.0"
    
    # CORS Origins can be a JSON array or comma-separated string
    CORS_ORIGINS: Union[str, List[str]] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    
    LOG_LEVEL: str = "INFO"
    MOCK_MODEL_LATENCY_SEC: float = 0.0
    UPLOAD_DIR: str = "./uploads"
    HISTORY_FILE: str = "./history.json"
    
    # ML Pipeline Settings
    DATASET_PATH: str = "./datasets"
    MODEL_PATH: str = "./saved_models"
    PLOTS_DIR: str = "./plots"
    REPORTS_DIR: str = "./reports"
    DEVICE: str = "cpu"
    BATCH_SIZE: int = 32
    EPOCHS: int = 20
    LEARNING_RATE: float = 0.001
    MODEL_TYPE: str = "random_forest"  # "random_forest", "cnn", or "transformer"
    
    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, str) and v.startswith("["):
            try:
                return json.loads(v)
            except Exception:
                return [v]
        return v

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

settings = Settings()

# Ensure critical directories exist
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.DATASET_PATH, exist_ok=True)
os.makedirs(settings.MODEL_PATH, exist_ok=True)
os.makedirs(settings.PLOTS_DIR, exist_ok=True)
os.makedirs(settings.REPORTS_DIR, exist_ok=True)
