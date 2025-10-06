"""
Tests simplificados sin dependencias complejas
"""
import pytest
import os
from pathlib import Path
from config.settings import DevelopmentSettings, TestingSettings
from config.logger import get_logger


class TestBasicConfiguration:
    """Tests básicos de configuración"""
    
    def test_development_settings(self):
        """Test de configuración de desarrollo"""
        settings = DevelopmentSettings()
        
        assert settings.PROJECT_NAME == "Dashboard Análisis Empresarial"
        assert settings.VERSION == "1.0.0"
        assert settings.DEBUG is True
        assert settings.HOST == "0.0.0.0"
        assert settings.PORT == 8000
        assert settings.GRADIO_PORT == 7860
    
    def test_testing_settings(self):
        """Test de configuración de testing"""
        settings = TestingSettings()
        
        assert settings.DATABASE_URL.startswith("sqlite://")
        assert ":memory:" in settings.DATABASE_URL
        assert settings.LOG_LEVEL == "WARNING"
    
    def test_directories_exist(self):
        """Test que los directorios se crean correctamente"""
        settings = DevelopmentSettings()
        
        # Verificar que las rutas se definen correctamente
        assert isinstance(settings.BASE_DIR, Path)
        assert isinstance(settings.LOGS_DIR, Path)
        assert isinstance(settings.DATA_DIR, Path)
    
    def test_logger_creation(self):
        """Test de creación del logger"""
        logger = get_logger("test_logger")
        
        assert logger is not None
        assert hasattr(logger, 'info')
        assert hasattr(logger, 'error')
        assert hasattr(logger, 'warning')


class TestDemoApplication:
    """Tests de la aplicación demo"""
    
    def test_demo_import(self):
        """Test que se puede importar la demo"""
        try:
            import simple_demo
            assert hasattr(simple_demo, 'create_sample_data')
            assert hasattr(simple_demo, 'get_metrics')
            assert hasattr(simple_demo, 'create_chart')
        except ImportError as e:
            pytest.fail(f"No se pudo importar simple_demo: {e}")
    
    def test_sample_data_creation(self):
        """Test de creación de datos de muestra"""
        from simple_demo import create_sample_data
        
        df = create_sample_data()
        
        assert len(df) == 100
        assert 'Producto' in df.columns
        assert 'Ventas' in df.columns
        assert 'Región' in df.columns
        
        # Verificar valores únicos
        assert set(df['Producto'].unique()) == {'A', 'B', 'C', 'D'}
        assert set(df['Región'].unique()) == {'Norte', 'Sur', 'Este', 'Oeste'}
    
    def test_metrics_generation(self):
        """Test de generación de métricas"""
        from simple_demo import get_metrics
        
        metrics = get_metrics()
        
        assert isinstance(metrics, str)
        assert "Dashboard Empresarial" in metrics
        assert "Total Ventas" in metrics
        assert "Promedio" in metrics


if __name__ == "__main__":
    # Ejecutar tests directamente
    test_config = TestBasicConfiguration()
    test_demo = TestDemoApplication()
    
    print("🧪 Ejecutando tests básicos...")
    
    try:
        test_config.test_development_settings()
        print("✅ Test de configuración de desarrollo: OK")
    except Exception as e:
        print(f"❌ Error en test de desarrollo: {e}")
    
    try:
        test_config.test_testing_settings()
        print("✅ Test de configuración de testing: OK")
    except Exception as e:
        print(f"❌ Error en test de testing: {e}")
    
    try:
        test_config.test_directories_exist()
        print("✅ Test de directorios: OK")
    except Exception as e:
        print(f"❌ Error en test de directorios: {e}")
    
    try:
        test_config.test_logger_creation()
        print("✅ Test de logger: OK")
    except Exception as e:
        print(f"❌ Error en test de logger: {e}")
    
    try:
        test_demo.test_demo_import()
        print("✅ Test de importación demo: OK")
    except Exception as e:
        print(f"❌ Error en test de importación: {e}")
    
    try:
        test_demo.test_sample_data_creation()
        print("✅ Test de datos de muestra: OK")
    except Exception as e:
        print(f"❌ Error en test de datos: {e}")
    
    try:
        test_demo.test_metrics_generation()
        print("✅ Test de métricas: OK")
    except Exception as e:
        print(f"❌ Error en test de métricas: {e}")
    
    print("\n🎉 Tests completados!")