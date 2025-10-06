"""
Logger centralizado para toda la aplicación
"""
import sys
from pathlib import Path
from loguru import logger
from config.settings import settings


def setup_logger():
    """Configurar el logger de la aplicación"""
    
    # Remover handler por defecto
    logger.remove()
    
    # Console handler con colores
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
               "<level>{level: <8}</level> | "
               "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
               "<level>{message}</level>",
        level=settings.LOG_LEVEL,
        colorize=True
    )
    
    # File handler para logs generales
    logger.add(
        settings.LOGS_DIR / "app.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}",
        level=settings.LOG_LEVEL,
        rotation=settings.LOG_ROTATION,
        retention=settings.LOG_RETENTION,
        compression="zip"
    )
    
    # File handler para errores
    logger.add(
        settings.LOGS_DIR / "errors.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}",
        level="ERROR",
        rotation="10 MB",
        retention="90 days",
        compression="zip"
    )
    
    # File handler para accesos (API)
    logger.add(
        settings.LOGS_DIR / "access.log",
        format="{time:YYYY-MM-DD HH:mm:ss} | {message}",
        level="INFO",
        rotation="5 MB",
        retention="30 days",
        filter=lambda record: "ACCESS" in record["extra"]
    )
    
    return logger


# Configurar logger al importar
app_logger = setup_logger()


def get_logger(name: str = None):
    """Obtener logger con nombre específico"""
    if name:
        return logger.bind(name=name)
    return logger


def log_access(method: str, path: str, status_code: int, duration: float):
    """Log específico para accesos a la API"""
    logger.bind(ACCESS=True).info(
        f"{method} {path} - Status: {status_code} - Duration: {duration:.3f}ms"
    )