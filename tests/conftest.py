"""
Configuración de tests y fixtures compartidos
"""
import pytest
import asyncio
import os
import tempfile
from datetime import datetime
from typing import Generator, AsyncGenerator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

# Configurar variables de entorno para testing
os.environ["ENVIRONMENT"] = "testing"

from config.settings import TestingSettings
from backend.database import Base
from backend.models import User, Sale, Metric

# Configuración de testing
test_settings = TestingSettings()


@pytest.fixture(scope="session")
def event_loop():
    """Crear loop de eventos para tests async"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def temp_db():
    """Crear base de datos temporal para tests"""
    # Crear archivo temporal
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    
    try:
        # Configurar engine
        engine = create_engine(f"sqlite:///{db_path}", echo=False)
        
        # Crear tablas
        Base.metadata.create_all(bind=engine)
        
        # Crear sesión
        TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        
        yield TestSessionLocal, engine
        
    finally:
        # Limpiar
        os.close(db_fd)
        os.unlink(db_path)


@pytest.fixture
async def async_temp_db():
    """Crear base de datos temporal asíncrona para tests"""
    # Crear archivo temporal
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    
    try:
        # Configurar engine asíncrono
        engine = create_async_engine(f"sqlite+aiosqlite:///{db_path}", echo=False)
        
        # Crear tablas
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        # Crear sesión
        TestAsyncSessionLocal = sessionmaker(
            bind=engine,
            class_=AsyncSession,
            autocommit=False,
            autoflush=False
        )
        
        yield TestAsyncSessionLocal, engine
        
        # Cerrar engine
        await engine.dispose()
        
    finally:
        # Limpiar
        os.close(db_fd)
        os.unlink(db_path)


@pytest.fixture
def sample_user_data():
    """Datos de usuario de ejemplo"""
    return {
        "username": "testuser",
        "email": "test@example.com",
        "full_name": "Usuario de Prueba",
        "is_active": True,
        "is_admin": False
    }


@pytest.fixture
def sample_sale_data():
    """Datos de venta de ejemplo"""
    return {
        "user_id": 1,
        "product_name": "Producto de Prueba",
        "quantity": 2,
        "unit_price": 100.00,
        "region": "Norte",
        "category": "Electrónicos"
    }


@pytest.fixture
def sample_users_batch():
    """Lote de usuarios de ejemplo"""
    return [
        {
            "username": f"user{i}",
            "email": f"user{i}@test.com",
            "full_name": f"Usuario {i}",
            "is_active": True,
            "is_admin": i == 0
        }
        for i in range(5)
    ]


@pytest.fixture
def sample_sales_batch():
    """Lote de ventas de ejemplo"""
    products = ["Laptop", "Mouse", "Teclado", "Monitor", "Tablet"]
    regions = ["Norte", "Sur", "Este", "Oeste", "Centro"]
    categories = ["Electrónicos", "Computadoras", "Accesorios"]
    
    return [
        {
            "user_id": (i % 5) + 1,
            "product_name": products[i % len(products)],
            "quantity": i + 1,
            "unit_price": 100.0 + (i * 50),
            "region": regions[i % len(regions)],
            "category": categories[i % len(categories)]
        }
        for i in range(10)
    ]


@pytest.fixture
async def populated_db(async_temp_db, sample_users_batch, sample_sales_batch):
    """Base de datos poblada con datos de prueba"""
    session_factory, engine = async_temp_db
    
    async with session_factory() as session:
        # Crear usuarios
        for user_data in sample_users_batch:
            user = User(**user_data)
            session.add(user)
        
        await session.commit()
        
        # Crear ventas
        for sale_data in sample_sales_batch:
            total_amount = sale_data["quantity"] * sale_data["unit_price"]
            sale = Sale(**sale_data, total_amount=total_amount)
            session.add(sale)
        
        # Crear métricas
        metrics_data = [
            {"metric_name": "conversion_rate", "metric_value": 0.15, "category": "marketing"},
            {"metric_name": "customer_satisfaction", "metric_value": 4.2, "category": "customer"}
        ]
        
        for metric_data in metrics_data:
            metric = Metric(**metric_data)
            session.add(metric)
        
        await session.commit()
    
    yield session_factory, engine


class MockAPIClient:
    """Cliente API mock para tests"""
    
    def __init__(self):
        self.requests = []
        self.responses = {}
    
    async def get(self, endpoint: str, params=None):
        """Mock GET request"""
        self.requests.append(("GET", endpoint, params))
        return self.responses.get(f"GET:{endpoint}", {"success": True})
    
    async def post(self, endpoint: str, data=None):
        """Mock POST request"""
        self.requests.append(("POST", endpoint, data))
        return self.responses.get(f"POST:{endpoint}", {"success": True})
    
    def set_response(self, method: str, endpoint: str, response: dict):
        """Establecer respuesta mock"""
        self.responses[f"{method}:{endpoint}"] = response
    
    def get_requests(self):
        """Obtener historial de requests"""
        return self.requests
    
    def clear(self):
        """Limpiar historial"""
        self.requests.clear()
        self.responses.clear()


@pytest.fixture
def mock_api_client():
    """Cliente API mock"""
    return MockAPIClient()


# Configuración de pytest
pytest_plugins = ["pytest_asyncio"]