"""
Test básico de configuración sin reflex
"""
import pytest
from config.settings import DevelopmentSettings


def test_development_settings():
    """Test básico de configuración de desarrollo"""
    settings = DevelopmentSettings()
    assert settings.PROJECT_NAME == "Dashboard Análisis Empresarial"
    assert settings.DEBUG is True
    assert settings.HOST == "0.0.0.0"


if __name__ == "__main__":
    test_development_settings()
    print("✅ Test básico pasó correctamente")