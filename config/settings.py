"""
Configuración principal del proyecto
"""
import os
from pathlib import Path
from typing import Dict, Any
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Configuración de la aplicación"""
    
    # Información del proyecto
    PROJECT_NAME: str = "Dashboard Análisis Empresarial"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "Dashboard con Gradio y Reflex"
    
    # Configuración del servidor
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    GRADIO_PORT: int = 7860
    DEBUG: bool = True
    
    # Base de datos
    DATABASE_URL: str = "sqlite:///./dashboard.db"
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
    LOG_ROTATION: str = "1 MB"
    LOG_RETENTION: str = "30 days"
    
    # Rutas
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    LOGS_DIR: Path = BASE_DIR / "logs"
    DATA_DIR: Path = BASE_DIR / "data"
    STATIC_DIR: Path = BASE_DIR / "static"
    
    # Configuración de cache
    CACHE_TTL: int = 3600  # 1 hora
    
    # Límites de API
    API_RATE_LIMIT: str = "100/minute"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Configuraciones por entorno
class DevelopmentSettings(Settings):
    """Configuración para desarrollo"""
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"


class TestingSettings(Settings):
    """Configuración para testing"""
    DATABASE_URL: str = "sqlite:///./test_dashboard.db"
    DEBUG: bool = True
    LOG_LEVEL: str = "WARNING"


class ProductionSettings(Settings):
    """Configuración para producción"""
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    HOST: str = "0.0.0.0"


def get_settings() -> Settings:
    """Obtener configuración según el entorno"""
    env = os.getenv("ENVIRONMENT", "development").lower()
    
    config_mapping = {
        "development": DevelopmentSettings,
        "testing": TestingSettings,
        "production": ProductionSettings
    }
    
    config_class = config_mapping.get(env, DevelopmentSettings)
    return config_class()


# Instancia global de configuración
settings = get_settings()

# Crear directorios necesarios
settings.LOGS_DIR.mkdir(exist_ok=True)
settings.DATA_DIR.mkdir(exist_ok=True)
settings.STATIC_DIR.mkdir(exist_ok=True)