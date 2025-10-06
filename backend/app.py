"""
Aplicación principal del backend con Reflex
"""
import reflex as rx
import asyncio
from config.settings import settings
from config.logger import get_logger
from .database import init_db
from .api import index, health_check, AppState

logger = get_logger(__name__)


class BackendConfig(rx.Config):
    """Configuración del backend Reflex"""
    app_name = "dashboard_backend"
    port = settings.PORT
    host = settings.HOST
    

# Configurar la aplicación Reflex
app = rx.App(
    state=AppState,
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"
    ]
)

# Aplicar tema y estilos globales
app.add_page(index, route="/")
app.add_page(health_check, route="/api/health")


async def startup_event():
    """Eventos de inicio de la aplicación"""
    try:
        logger.info("Iniciando backend con Reflex...")
        
        # Inicializar base de datos
        await init_db()
        
        logger.info("Backend iniciado correctamente")
        logger.info(f"Servidor ejecutándose en http://{settings.HOST}:{settings.PORT}")
        
    except Exception as e:
        logger.error(f"Error al iniciar backend: {e}")
        raise


def main():
    """Función principal para ejecutar el backend"""
    try:
        # Ejecutar eventos de inicio
        asyncio.run(startup_event())
        
        # Configurar la app
        app.compile()
        
        logger.info("Backend Reflex compilado y listo")
        
    except Exception as e:
        logger.error(f"Error crítico en el backend: {e}")
        raise


if __name__ == "__main__":
    main()