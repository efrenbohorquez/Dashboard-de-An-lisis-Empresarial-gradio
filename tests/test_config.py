"""
Tests para la configuración y logging
"""
import pytest
import os
import tempfile
from pathlib import Path
from config.settings import Settings, DevelopmentSettings, TestingSettings, ProductionSettings, get_settings
from config.logger import setup_logger, get_logger


class TestSettings:
    """Tests para la configuración"""
    
    def test_default_settings(self):
        """Test configuración por defecto"""
        settings = Settings()
        
        assert settings.PROJECT_NAME == "Dashboard Análisis Empresarial"
        assert settings.VERSION == "1.0.0"
        assert settings.HOST == "0.0.0.0"
        assert settings.PORT == 8000
        assert settings.GRADIO_PORT == 7860
        assert settings.DEBUG is True
        assert settings.DATABASE_URL == "sqlite:///./dashboard.db"
    
    def test_development_settings(self):
        """Test configuración de desarrollo"""
        settings = DevelopmentSettings()
        
        assert settings.DEBUG is True
        assert settings.LOG_LEVEL == "DEBUG"
    
    def test_testing_settings(self):
        """Test configuración de testing"""
        settings = TestingSettings()
        
        assert "test_dashboard.db" in settings.DATABASE_URL
        assert settings.DEBUG is True
        assert settings.LOG_LEVEL == "WARNING"
    
    def test_production_settings(self):
        """Test configuración de producción"""
        settings = ProductionSettings()
        
        assert settings.DEBUG is False
        assert settings.LOG_LEVEL == "INFO"
        assert settings.HOST == "0.0.0.0"
    
    def test_get_settings_development(self):
        """Test obtener configuración de desarrollo"""
        # Establecer variable de entorno
        os.environ["ENVIRONMENT"] = "development"
        
        settings = get_settings()
        
        assert isinstance(settings, DevelopmentSettings)
        assert settings.DEBUG is True
        
        # Limpiar
        if "ENVIRONMENT" in os.environ:
            del os.environ["ENVIRONMENT"]
    
    def test_get_settings_testing(self):
        """Test obtener configuración de testing"""
        # Establecer variable de entorno
        os.environ["ENVIRONMENT"] = "testing"
        
        settings = get_settings()
        
        assert isinstance(settings, TestingSettings)
        assert "test_dashboard.db" in settings.DATABASE_URL
        
        # Limpiar
        if "ENVIRONMENT" in os.environ:
            del os.environ["ENVIRONMENT"]
    
    def test_get_settings_production(self):
        """Test obtener configuración de producción"""
        # Establecer variable de entorno
        os.environ["ENVIRONMENT"] = "production"
        
        settings = get_settings()
        
        assert isinstance(settings, ProductionSettings)
        assert settings.DEBUG is False
        
        # Limpiar
        if "ENVIRONMENT" in os.environ:
            del os.environ["ENVIRONMENT"]
    
    def test_get_settings_invalid_environment(self):
        """Test obtener configuración con entorno inválido"""
        # Establecer variable de entorno inválida
        os.environ["ENVIRONMENT"] = "invalid"
        
        settings = get_settings()
        
        # Debe regresar configuración de desarrollo por defecto
        assert isinstance(settings, DevelopmentSettings)
        
        # Limpiar
        if "ENVIRONMENT" in os.environ:
            del os.environ["ENVIRONMENT"]
    
    def test_settings_paths_creation(self):
        """Test creación de rutas necesarias"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Modificar temporalmente BASE_DIR
            settings = Settings()
            settings.BASE_DIR = Path(temp_dir)
            settings.LOGS_DIR = settings.BASE_DIR / "logs"
            settings.DATA_DIR = settings.BASE_DIR / "data"
            settings.STATIC_DIR = settings.BASE_DIR / "static"
            
            # Crear directorios
            settings.LOGS_DIR.mkdir(exist_ok=True)
            settings.DATA_DIR.mkdir(exist_ok=True)
            settings.STATIC_DIR.mkdir(exist_ok=True)
            
            # Verificar que se crearon
            assert settings.LOGS_DIR.exists()
            assert settings.DATA_DIR.exists()
            assert settings.STATIC_DIR.exists()


class TestLogging:
    """Tests para el sistema de logging"""
    
    def test_setup_logger(self):
        """Test configuración del logger"""
        logger = setup_logger()
        
        assert logger is not None
        # Verificar que se pueden hacer logs
        logger.info("Test log message")
        logger.warning("Test warning message")
        logger.error("Test error message")
    
    def test_get_logger_without_name(self):
        """Test obtener logger sin nombre"""
        logger = get_logger()
        
        assert logger is not None
        logger.info("Test message without name")
    
    def test_get_logger_with_name(self):
        """Test obtener logger con nombre"""
        logger = get_logger("test_module")
        
        assert logger is not None
        logger.info("Test message with name")
    
    def test_logger_levels(self):
        """Test diferentes niveles de logging"""
        logger = get_logger("test_levels")
        
        # Verificar que no lance errores
        logger.debug("Debug message")
        logger.info("Info message")
        logger.warning("Warning message")
        logger.error("Error message")
        logger.critical("Critical message")
    
    def test_logger_with_extra_context(self):
        """Test logger con contexto adicional"""
        logger = get_logger("test_context")
        
        # Logger con contexto adicional
        logger = logger.bind(user_id=123, request_id="abc-123")
        logger.info("Message with context")
    
    def test_log_access_function(self):
        """Test función específica para logs de acceso"""
        from config.logger import log_access
        
        # Verificar que no lance errores
        log_access("GET", "/api/users", 200, 150.5)
        log_access("POST", "/api/sales", 201, 250.0)
        log_access("GET", "/api/dashboard", 404, 50.0)


class TestEnvironmentVariables:
    """Tests para variables de entorno"""
    
    def test_env_file_support(self):
        """Test soporte para archivo .env"""
        # Crear archivo .env temporal
        with tempfile.NamedTemporaryFile(mode='w', suffix='.env', delete=False) as f:
            f.write("PROJECT_NAME=Test Project\n")
            f.write("DEBUG=false\n")
            f.write("PORT=9000\n")
            env_file = f.name
        
        try:
            # Crear configuración que use el archivo
            class TestSettings(Settings):
                class Config:
                    env_file = env_file
            
            settings = TestSettings()
            
            # Verificar que se leyeron las variables
            assert settings.PROJECT_NAME == "Test Project"
            assert settings.DEBUG is False
            assert settings.PORT == 9000
            
        finally:
            # Limpiar archivo temporal
            os.unlink(env_file)
    
    def test_environment_override(self):
        """Test override con variables de entorno"""
        # Establecer variable de entorno
        os.environ["PROJECT_NAME"] = "Env Project Name"
        os.environ["PORT"] = "8888"
        
        try:
            settings = Settings()
            
            # Verificar que se usaron las variables de entorno
            assert settings.PROJECT_NAME == "Env Project Name"
            assert settings.PORT == 8888
            
        finally:
            # Limpiar variables de entorno
            if "PROJECT_NAME" in os.environ:
                del os.environ["PROJECT_NAME"]
            if "PORT" in os.environ:
                del os.environ["PORT"]


class TestConfigValidation:
    """Tests para validación de configuración"""
    
    def test_required_settings(self):
        """Test configuraciones requeridas"""
        settings = Settings()
        
        # Verificar que las configuraciones críticas están presentes
        assert settings.PROJECT_NAME is not None
        assert settings.VERSION is not None
        assert settings.HOST is not None
        assert settings.PORT is not None
        assert settings.DATABASE_URL is not None
    
    def test_path_settings_are_paths(self):
        """Test que las configuraciones de rutas son Path objects"""
        settings = Settings()
        
        assert isinstance(settings.BASE_DIR, Path)
        assert isinstance(settings.LOGS_DIR, Path)
        assert isinstance(settings.DATA_DIR, Path)
        assert isinstance(settings.STATIC_DIR, Path)
    
    def test_port_ranges(self):
        """Test rangos válidos de puertos"""
        settings = Settings()
        
        # Verificar que los puertos están en rangos válidos
        assert 1 <= settings.PORT <= 65535
        assert 1 <= settings.GRADIO_PORT <= 65535
        
        # Verificar que son diferentes si están en el mismo host
        if settings.HOST == "0.0.0.0":
            assert settings.PORT != settings.GRADIO_PORT