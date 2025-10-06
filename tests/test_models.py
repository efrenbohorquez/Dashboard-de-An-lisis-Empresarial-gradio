"""
Tests para los modelos de datos
"""
import pytest
from datetime import datetime
from sqlalchemy.exc import IntegrityError
from backend.models import User, Sale, Metric, UserCreate, SaleCreate
from pydantic import ValidationError


class TestUserModel:
    """Tests para el modelo User"""
    
    def test_create_user_valid(self, temp_db):
        """Test crear usuario válido"""
        session_factory, engine = temp_db
        
        with session_factory() as session:
            user = User(
                username="testuser",
                email="test@example.com",
                full_name="Test User",
                is_active=True,
                is_admin=False
            )
            
            session.add(user)
            session.commit()
            session.refresh(user)
            
            assert user.id is not None
            assert user.username == "testuser"
            assert user.email == "test@example.com"
            assert user.is_active is True
            assert user.is_admin is False
            assert isinstance(user.created_at, datetime)
    
    def test_user_unique_constraints(self, temp_db):
        """Test restricciones de unicidad"""
        session_factory, engine = temp_db
        
        with session_factory() as session:
            # Primer usuario
            user1 = User(
                username="testuser",
                email="test@example.com",
                full_name="Test User 1"
            )
            session.add(user1)
            session.commit()
            
            # Usuario duplicado (mismo username)
            user2 = User(
                username="testuser",
                email="different@example.com",
                full_name="Test User 2"
            )
            session.add(user2)
            
            with pytest.raises(IntegrityError):
                session.commit()


class TestSaleModel:
    """Tests para el modelo Sale"""
    
    def test_create_sale_valid(self, temp_db, sample_user_data):
        """Test crear venta válida"""
        session_factory, engine = temp_db
        
        with session_factory() as session:
            # Crear usuario primero
            user = User(**sample_user_data)
            session.add(user)
            session.commit()
            session.refresh(user)
            
            # Crear venta
            sale = Sale(
                user_id=user.id,
                product_name="Test Product",
                quantity=2,
                unit_price=100.00,
                total_amount=200.00,
                region="Norte",
                category="Electrónicos"
            )
            
            session.add(sale)
            session.commit()
            session.refresh(sale)
            
            assert sale.id is not None
            assert sale.user_id == user.id
            assert sale.product_name == "Test Product"
            assert sale.quantity == 2
            assert sale.unit_price == 100.00
            assert sale.total_amount == 200.00
            assert isinstance(sale.sale_date, datetime)
    
    def test_sale_foreign_key_constraint(self, temp_db):
        """Test restricción de clave foránea"""
        session_factory, engine = temp_db
        
        with session_factory() as session:
            # Intentar crear venta sin usuario válido
            sale = Sale(
                user_id=999,  # Usuario inexistente
                product_name="Test Product",
                quantity=1,
                unit_price=100.00,
                total_amount=100.00,
                region="Norte",
                category="Electrónicos"
            )
            
            session.add(sale)
            
            with pytest.raises(IntegrityError):
                session.commit()


class TestPydanticModels:
    """Tests para modelos Pydantic"""
    
    def test_user_create_valid(self):
        """Test validación de UserCreate"""
        user_data = {
            "username": "testuser",
            "email": "test@example.com",
            "full_name": "Test User"
        }
        
        user = UserCreate(**user_data)
        
        assert user.username == "testuser"
        assert user.email == "test@example.com"
        assert user.full_name == "Test User"
        assert user.is_active is True
        assert user.is_admin is False
    
    def test_user_create_invalid_email(self):
        """Test validación de email inválido"""
        user_data = {
            "username": "testuser",
            "email": "invalid-email",
            "full_name": "Test User"
        }
        
        with pytest.raises(ValidationError) as exc_info:
            UserCreate(**user_data)
        
        assert "Email inválido" in str(exc_info.value)
    
    def test_sale_create_valid(self):
        """Test validación de SaleCreate"""
        sale_data = {
            "user_id": 1,
            "product_name": "Test Product",
            "quantity": 2,
            "unit_price": 100.00,
            "region": "Norte",
            "category": "Electrónicos"
        }
        
        sale = SaleCreate(**sale_data)
        
        assert sale.user_id == 1
        assert sale.product_name == "Test Product"
        assert sale.quantity == 2
        assert sale.unit_price == 100.00
        assert sale.region == "Norte"
        assert sale.category == "Electrónicos"
    
    def test_sale_create_invalid_quantity(self):
        """Test validación de cantidad inválida"""
        sale_data = {
            "user_id": 1,
            "product_name": "Test Product",
            "quantity": 0,  # Inválido
            "unit_price": 100.00,
            "region": "Norte",
            "category": "Electrónicos"
        }
        
        with pytest.raises(ValidationError) as exc_info:
            SaleCreate(**sale_data)
        
        assert "Cantidad debe ser mayor a 0" in str(exc_info.value)
    
    def test_sale_create_invalid_price(self):
        """Test validación de precio inválido"""
        sale_data = {
            "user_id": 1,
            "product_name": "Test Product",
            "quantity": 1,
            "unit_price": -50.00,  # Inválido
            "region": "Norte",
            "category": "Electrónicos"
        }
        
        with pytest.raises(ValidationError) as exc_info:
            SaleCreate(**sale_data)
        
        assert "Precio debe ser mayor a 0" in str(exc_info.value)


class TestMetricModel:
    """Tests para el modelo Metric"""
    
    def test_create_metric_valid(self, temp_db):
        """Test crear métrica válida"""
        session_factory, engine = temp_db
        
        with session_factory() as session:
            metric = Metric(
                metric_name="conversion_rate",
                metric_value=0.15,
                category="marketing"
            )
            
            session.add(metric)
            session.commit()
            session.refresh(metric)
            
            assert metric.id is not None
            assert metric.metric_name == "conversion_rate"
            assert metric.metric_value == 0.15
            assert metric.category == "marketing"
            assert isinstance(metric.metric_date, datetime)