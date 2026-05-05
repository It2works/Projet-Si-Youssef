"""
Configuration management for the Alarm Analysis API
Handles environment variables and application settings
"""

import os
from typing import Optional
from pathlib import Path
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    """Application settings"""

    # API Settings
    app_name: str = "Industrial Alarm Analysis API"
    app_version: str = "1.0.0"
    api_prefix: str = "/api/v1"
    debug: bool = False
    environment: str = "development"

    # Server Settings
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True
    workers: int = 1

    # CORS Settings
    cors_origins: list = ["*"]
    cors_methods: list = ["GET", "POST", "PUT", "DELETE"]
    cors_headers: list = ["*"]

    # Model Settings
    model_name: str = "Qwen/Qwen2.5-7B-Instruct"
    model_device: str = "cuda"  # cuda or cpu
    use_4bit: bool = True
    max_tokens: int = 2048
    temperature: float = 0.7
    top_p: float = 0.9
    top_k: int = 50

    # Model Performance Settings
    max_batch_size: int = 8
    max_concurrent_requests: int = 4
    request_timeout: int = 300  # seconds

    # Memory Settings
    max_gpu_memory: Optional[float] = None  # GB
    enable_memory_management: bool = True

    # Knowledge Base Settings
    csv_path: str = "Export_Alarme_FP_01.csv"
    knowledge_base_refresh_interval: int = 3600  # seconds

    # Logging Settings
    log_level: str = "INFO"
    log_file: str = "logs/api.log"
    log_rotation: str = "500 MB"
    log_retention: str = "7 days"

    # Security Settings
    api_key_enabled: bool = False
    api_key_header: str = "X-API-Key"
    allowed_api_keys: list = []

    # Rate Limiting
    rate_limit_enabled: bool = False
    rate_limit_requests: int = 100
    rate_limit_period: int = 60  # seconds

    # Monitoring
    enable_metrics: bool = True
    metrics_port: int = 9090
    enable_health_check: bool = True

    # Processing Settings
    default_analysis_mode: str = "correlated"
    max_alarms_per_batch: int = 50
    stream_buffer_size: int = 100
    stream_timeout: int = 300  # seconds

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"

@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()

def get_project_root() -> Path:
    """Get the project root directory"""
    return Path(__file__).parent.parent

def get_logs_dir() -> Path:
    """Get the logs directory"""
    logs_dir = get_project_root() / "logs"
    logs_dir.mkdir(exist_ok=True)
    return logs_dir

def get_data_dir() -> Path:
    """Get the data directory"""
    data_dir = get_project_root() / "data"
    data_dir.mkdir(exist_ok=True)
    return data_dir

def validate_settings(settings: Settings) -> bool:
    """Validate application settings"""
    errors = []

    # Validate model settings
    if settings.model_device not in ["cuda", "cpu"]:
        errors.append(f"Invalid model_device: {settings.model_device}")

    # Validate server settings
    if not (1 <= settings.port <= 65535):
        errors.append(f"Invalid port: {settings.port}")

    # Validate batch sizes
    if settings.max_batch_size < 1:
        errors.append("max_batch_size must be at least 1")

    # Validate request timeout
    if settings.request_timeout < 1:
        errors.append("request_timeout must be at least 1 second")

    if errors:
        raise ValueError(f"Configuration errors: {', '.join(errors)}")

    return True

# Environment-specific configurations
class DevelopmentSettings(Settings):
    """Development environment settings"""
    debug: bool = True
    environment: str = "development"
    reload: bool = True
    log_level: str = "DEBUG"

class ProductionSettings(Settings):
    """Production environment settings"""
    debug: bool = False
    environment: str = "production"
    reload: bool = False
    workers: int = 4
    log_level: str = "INFO"
    api_key_enabled: bool = True
    rate_limit_enabled: bool = True

def get_environment_settings() -> Settings:
    """Get settings based on current environment"""
    environment = os.getenv("ENVIRONMENT", "development").lower()

    if environment == "production":
        return ProductionSettings()
    else:
        return DevelopmentSettings()

# Configuration validation and initialization
def initialize_config() -> Settings:
    """Initialize and validate configuration"""
    settings = get_environment_settings()

    # Validate settings
    validate_settings(settings)

    # Create necessary directories
    get_logs_dir()
    get_data_dir()

    return settings