"""
Tests para las utilidades
"""
import pytest
import json
from datetime import datetime
from decimal import Decimal
from backend.utils import (
    DateTimeEncoder, 
    DataValidator, 
    DataProcessor, 
    CacheManager, 
    SecurityUtils,
    APIClient
)


class TestDateTimeEncoder:
    """Tests para el encoder JSON personalizado"""
    
    def test_encode_datetime(self):
        """Test codificación de datetime"""
        dt = datetime(2024, 10, 1, 12, 30, 45)
        encoded = json.dumps(dt, cls=DateTimeEncoder)
        
        assert '"2024-10-01T12:30:45"' == encoded
    
    def test_encode_decimal(self):
        """Test codificación de Decimal"""
        decimal_value = Decimal('123.45')
        encoded = json.dumps(decimal_value, cls=DateTimeEncoder)
        
        assert '123.45' == encoded
    
    def test_encode_regular_types(self):
        """Test codificación de tipos regulares"""
        data = {
            "string": "test",
            "int": 123,
            "float": 45.67,
            "bool": True,
            "list": [1, 2, 3]
        }
        
        encoded = json.dumps(data, cls=DateTimeEncoder)
        decoded = json.loads(encoded)
        
        assert decoded == data


class TestDataValidator:
    """Tests para el validador de datos"""
    
    def test_validate_user_data_valid(self):
        """Test validación de datos de usuario válidos"""
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "full_name": "Test User"
        }
        
        result = DataValidator.validate_user_data(user_data)
        
        assert result["valid"] is True
        assert len(result["errors"]) == 0
    
    def test_validate_user_data_missing_fields(self):
        """Test validación con campos faltantes"""
        user_data = {
            "username": "testuser"
            # email y full_name faltantes
        }
        
        result = DataValidator.validate_user_data(user_data)
        
        assert result["valid"] is False
        assert "Campo email es requerido" in result["errors"]
        assert "Campo full_name es requerido" in result["errors"]
    
    def test_validate_user_data_invalid_email(self):
        """Test validación con email inválido"""
        user_data = {
            "username": "testuser",
            "email": "invalid-email",
            "full_name": "Test User"
        }
        
        result = DataValidator.validate_user_data(user_data)
        
        assert result["valid"] is False
        assert "Email inválido" in result["errors"]
    
    def test_validate_user_data_short_username(self):
        """Test validación con username muy corto"""
        user_data = {
            "username": "ab",  # Muy corto
            "email": "test@example.com",
            "full_name": "Test User"
        }
        
        result = DataValidator.validate_user_data(user_data)
        
        assert result["valid"] is False
        assert "Username debe tener al menos 3 caracteres" in result["errors"]
    
    def test_validate_sale_data_valid(self):
        """Test validación de datos de venta válidos"""
        sale_data = {
            "user_id": 1,
            "product_name": "Test Product",
            "quantity": 2,
            "unit_price": 100.00,
            "region": "Norte",
            "category": "Electrónicos"
        }
        
        result = DataValidator.validate_sale_data(sale_data)
        
        assert result["valid"] is True
        assert len(result["errors"]) == 0
    
    def test_validate_sale_data_invalid_quantity(self):
        """Test validación con cantidad inválida"""
        sale_data = {
            "user_id": 1,
            "product_name": "Test Product",
            "quantity": 0,  # Inválido
            "unit_price": 100.00,
            "region": "Norte",
            "category": "Electrónicos"
        }
        
        result = DataValidator.validate_sale_data(sale_data)
        
        assert result["valid"] is False
        assert "Cantidad debe ser mayor a 0" in result["errors"]
    
    def test_validate_sale_data_invalid_price(self):
        """Test validación con precio inválido"""
        sale_data = {
            "user_id": 1,
            "product_name": "Test Product",
            "quantity": 1,
            "unit_price": -50.00,  # Inválido
            "region": "Norte",
            "category": "Electrónicos"
        }
        
        result = DataValidator.validate_sale_data(sale_data)
        
        assert result["valid"] is False
        assert "Precio unitario debe ser mayor a 0" in result["errors"]


class TestDataProcessor:
    """Tests para el procesador de datos"""
    
    def test_process_sales_data_valid(self):
        """Test procesamiento de datos de ventas válidos"""
        sales_data = [
            {"total_amount": 100.0, "sale_date": "2024-10-01"},
            {"total_amount": 200.0, "sale_date": "2024-10-01"},
            {"total_amount": 150.0, "sale_date": "2024-10-02"}
        ]
        
        result = DataProcessor.process_sales_data(sales_data)
        
        assert "total_revenue" in result
        assert "total_transactions" in result
        assert "avg_transaction" in result
        assert "trends" in result
        
        assert result["total_revenue"] == 450.0
        assert result["total_transactions"] == 3
        assert result["avg_transaction"] == 150.0
        assert len(result["trends"]) > 0
    
    def test_process_sales_data_empty(self):
        """Test procesamiento con datos vacíos"""
        sales_data = []
        
        result = DataProcessor.process_sales_data(sales_data)
        
        assert result["total_revenue"] == 0
        assert result["total_transactions"] == 0
        assert result["avg_transaction"] == 0
        assert result["trends"] == []
    
    def test_generate_report_data(self):
        """Test generación de datos para reportes"""
        analytics = {
            "total_sales": 1000.0,
            "total_transactions": 10,
            "avg_transaction": 100.0,
            "top_products": [{"product": "A", "revenue": 500}],
            "sales_by_region": [{"region": "Norte", "revenue": 600}],
            "monthly_trends": [{"month": "2024-10", "revenue": 1000}]
        }
        
        result = DataProcessor.generate_report_data(analytics)
        
        assert "summary" in result
        assert "top_performers" in result
        assert "trends" in result
        assert "generated_at" in result
        
        assert result["summary"]["total_sales"] == 1000.0
        assert len(result["top_performers"]["products"]) == 1
        assert len(result["top_performers"]["regions"]) == 1


class TestCacheManager:
    """Tests para el gestor de caché"""
    
    def test_set_and_get(self):
        """Test establecer y obtener valores"""
        cache = CacheManager()
        
        cache.set("test_key", "test_value")
        result = cache.get("test_key")
        
        assert result == "test_value"
    
    def test_get_nonexistent_key(self):
        """Test obtener clave inexistente"""
        cache = CacheManager()
        
        result = cache.get("nonexistent_key")
        
        assert result is None
    
    def test_delete_key(self):
        """Test eliminar clave"""
        cache = CacheManager()
        
        cache.set("test_key", "test_value")
        cache.delete("test_key")
        result = cache.get("test_key")
        
        assert result is None
    
    def test_clear_cache(self):
        """Test limpiar todo el caché"""
        cache = CacheManager()
        
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        cache.clear()
        
        assert cache.get("key1") is None
        assert cache.get("key2") is None
    
    def test_cache_expiration(self):
        """Test expiración del caché"""
        import time
        cache = CacheManager()
        
        cache.set("test_key", "test_value")
        
        # Obtener con tiempo de expiración muy corto
        result = cache.get("test_key", max_age_seconds=0.1)
        assert result == "test_value"
        
        # Esperar a que expire
        time.sleep(0.2)
        result = cache.get("test_key", max_age_seconds=0.1)
        assert result is None


class TestSecurityUtils:
    """Tests para utilidades de seguridad"""
    
    def test_hash_password(self):
        """Test hasheo de contraseña"""
        password = "test_password_123"
        hashed = SecurityUtils.hash_password(password)
        
        assert hashed != password
        assert len(hashed) == 64  # SHA-256 produce hash de 64 caracteres
        assert isinstance(hashed, str)
    
    def test_verify_password_correct(self):
        """Test verificar contraseña correcta"""
        password = "test_password_123"
        hashed = SecurityUtils.hash_password(password)
        
        result = SecurityUtils.verify_password(password, hashed)
        
        assert result is True
    
    def test_verify_password_incorrect(self):
        """Test verificar contraseña incorrecta"""
        password = "test_password_123"
        wrong_password = "wrong_password"
        hashed = SecurityUtils.hash_password(password)
        
        result = SecurityUtils.verify_password(wrong_password, hashed)
        
        assert result is False
    
    def test_sanitize_input_clean(self):
        """Test sanitizar entrada limpia"""
        text = "This is clean text 123"
        result = SecurityUtils.sanitize_input(text)
        
        assert result == text
    
    def test_sanitize_input_dangerous(self):
        """Test sanitizar entrada peligrosa"""
        text = "<script>alert('xss')</script>"
        result = SecurityUtils.sanitize_input(text)
        
        assert "<" not in result
        assert ">" not in result
        assert "scriptalert('xss')/script" == result
    
    def test_sanitize_input_non_string(self):
        """Test sanitizar entrada que no es string"""
        result = SecurityUtils.sanitize_input(123)
        
        assert result == ""
        
        result = SecurityUtils.sanitize_input(None)
        
        assert result == ""


class TestAPIClient:
    """Tests para el cliente API"""
    
    @pytest.mark.asyncio
    async def test_api_client_initialization(self):
        """Test inicialización del cliente API"""
        client = APIClient("http://test.example.com")
        
        assert client.base_url == "http://test.example.com"
        assert "Content-Type" in client.session.headers
        assert client.session.headers["Content-Type"] == "application/json"
    
    def test_api_client_close(self):
        """Test cerrar cliente API"""
        client = APIClient()
        
        # Verificar que se puede cerrar sin errores
        client.close()
        
        # Después de cerrar, la sesión debe estar cerrada
        assert client.session.adapters == {}