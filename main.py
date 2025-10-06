"""
Aplicación principal que orquesta frontend y backend
"""
import threading
import time
import signal
import sys
from concurrent.futures import ThreadPoolExecutor
from config.settings import settings
from config.logger import get_logger
from backend.app import main as backend_main
from frontend.app import main as frontend_main

logger = get_logger(__name__)


class ApplicationManager:
    """Gestor principal de la aplicación"""
    
    def __init__(self):
        self.backend_thread = None
        self.frontend_thread = None
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.shutdown_event = threading.Event()
    
    def start_backend(self):
        """Iniciar backend en hilo separado"""
        try:
            logger.info("🚀 Iniciando backend...")
            backend_main()
        except Exception as e:
            logger.error(f"❌ Error en backend: {e}")
            raise
    
    def start_frontend(self):
        """Iniciar frontend en hilo separado"""
        try:
            # Esperar a que el backend esté listo
            time.sleep(2)
            logger.info("🎨 Iniciando frontend...")
            frontend_main()
        except Exception as e:
            logger.error(f"❌ Error en frontend: {e}")
            raise
    
    def start(self):
        """Iniciar toda la aplicación"""
        try:
            logger.info("=" * 60)
            logger.info("🚀 INICIANDO DASHBOARD EMPRESARIAL")
            logger.info("=" * 60)
            logger.info(f"📊 Proyecto: {settings.PROJECT_NAME}")
            logger.info(f"🔢 Versión: {settings.VERSION}")
            logger.info(f"🌐 Entorno: {settings.__class__.__name__}")
            logger.info(f"🏠 Host: {settings.HOST}")
            logger.info(f"🔌 Puerto Backend: {settings.PORT}")
            logger.info(f"🔌 Puerto Frontend: {settings.GRADIO_PORT}")
            logger.info("=" * 60)
            
            # Configurar manejador de señales
            signal.signal(signal.SIGINT, self._signal_handler)
            signal.signal(signal.SIGTERM, self._signal_handler)
            
            # Iniciar servicios en hilos separados
            backend_future = self.executor.submit(self.start_backend)
            frontend_future = self.executor.submit(self.start_frontend)
            
            logger.info("✅ Servicios iniciados correctamente")
            logger.info(f"🔗 Backend disponible en: http://{settings.HOST}:{settings.PORT}")
            logger.info(f"🔗 Frontend disponible en: http://{settings.HOST}:{settings.GRADIO_PORT}")
            logger.info("=" * 60)
            logger.info("🎯 Presiona Ctrl+C para detener la aplicación")
            logger.info("=" * 60)
            
            # Esperar hasta que se reciba señal de parada
            self.shutdown_event.wait()
            
            logger.info("🛑 Deteniendo aplicación...")
            
            # Cancelar futures si están corriendo
            backend_future.cancel()
            frontend_future.cancel()
            
            logger.info("✅ Aplicación detenida correctamente")
            
        except KeyboardInterrupt:
            logger.info("🛑 Interrupción detectada, cerrando aplicación...")
        except Exception as e:
            logger.error(f"❌ Error crítico: {e}")
            raise
        finally:
            self.cleanup()
    
    def _signal_handler(self, signum, _frame):
        """Manejar señales del sistema"""
        logger.info(f"📡 Señal {signum} recibida, iniciando cierre...")
        self.shutdown_event.set()
    
    def cleanup(self):
        """Limpiar recursos"""
        try:
            logger.info("🧹 Limpiando recursos...")
            
            # Cerrar executor
            self.executor.shutdown(wait=True)
            
            logger.info("✅ Recursos limpiados")
            
        except (OSError, RuntimeError) as e:
            logger.error(f"❌ Error en limpieza: {e}")


def print_startup_banner():
    """Mostrar banner de inicio"""
    banner = """
    ██████╗  █████╗ ███████╗██╗  ██╗██████╗  ██████╗  █████╗ ██████╗ ██████╗ 
    ██╔══██╗██╔══██╗██╔════╝██║  ██║██╔══██╗██╔═══██╗██╔══██╗██╔══██╗██╔══██╗
    ██║  ██║███████║███████╗███████║██████╔╝██║   ██║███████║██████╔╝██║  ██║
    ██║  ██║██╔══██║╚════██║██╔══██║██╔══██╗██║   ██║██╔══██║██╔══██╗██║  ██║
    ██████╔╝██║  ██║███████║██║  ██║██████╔╝╚██████╔╝██║  ██║██║  ██║██████╔╝
    ╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═════╝  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝ 
    
                    📊 DASHBOARD DE ANÁLISIS EMPRESARIAL 📊
                         🚀 Con Gradio + Reflex 🚀
    """
    print(banner)


def main():
    """Función principal"""
    try:
        # Mostrar banner
        print_startup_banner()
        
        # Crear y iniciar aplicación
        app_manager = ApplicationManager()
        app_manager.start()
        
    except KeyboardInterrupt:
        logger.info("🛑 Aplicación interrumpida por el usuario")
        sys.exit(0)
    except (RuntimeError, OSError) as e:
        logger.error(f"❌ Error fatal: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()