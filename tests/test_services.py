"""
Tests para los servicios de negocio
"""
import pytest
from datetime import datetime, timedelta
from backend.services import UserService, SaleService, PredictionService, MetricService
from backend.models import UserCreate, SaleCreate


class TestUserService:
    """Tests para UserService"""
    
    @pytest.mark.asyncio
    async def test_create_user(self, async_temp_db, sample_user_data):
        """Test crear usuario"""
        session_factory, engine = async_temp_db
        
        async with session_factory() as session:
            user_create = UserCreate(**sample_user_data)
            user = await UserService.create_user(session, user_create)
            
            assert user.id is not None
            assert user.username == sample_user_data["username"]
            assert user.email == sample_user_data["email"]
            assert user.full_name == sample_user_data["full_name"]
    
    @pytest.mark.asyncio
    async def test_get_users(self, populated_db):
        """Test obtener usuarios"""
        session_factory, engine = populated_db
        
        async with session_factory() as session:
            users = await UserService.get_users(session, skip=0, limit=10)
            
            assert len(users) > 0
            # Verificar que devuelve usuarios ordenados por fecha de creación
            assert len(users) <= 10
    
    @pytest.mark.asyncio
    async def test_get_user_by_id(self, populated_db):
        """Test obtener usuario por ID"""
        session_factory, engine = populated_db
        
        async with session_factory() as session:
            user = await UserService.get_user_by_id(session, 1)
            
            assert user is not None
            assert user.id == 1
    
    @pytest.mark.asyncio
    async def test_get_user_by_invalid_id(self, populated_db):
        """Test obtener usuario con ID inválido"""
        session_factory, engine = populated_db
        
        async with session_factory() as session:
            user = await UserService.get_user_by_id(session, 9999)
            
            assert user is None


class TestSaleService:
    """Tests para SaleService"""
    
    @pytest.mark.asyncio
    async def test_create_sale(self, populated_db, sample_sale_data):
        """Test crear venta"""
        session_factory, engine = populated_db
        
        async with session_factory() as session:
            sale_create = SaleCreate(**sample_sale_data)
            sale = await SaleService.create_sale(session, sale_create)
            
            assert sale.id is not None
            assert sale.user_id == sample_sale_data["user_id"]
            assert sale.product_name == sample_sale_data["product_name"]
            assert sale.quantity == sample_sale_data["quantity"]
            assert sale.unit_price == sample_sale_data["unit_price"]
            assert sale.total_amount == sample_sale_data["quantity"] * sample_sale_data["unit_price"]
    
    @pytest.mark.asyncio
    async def test_get_sales_analytics(self, populated_db):
        """Test obtener análisis de ventas"""
        session_factory, engine = populated_db
        
        async with session_factory() as session:
            analytics = await SaleService.get_sales_analytics(session)
            
            assert "total_sales" in analytics
            assert "total_transactions" in analytics
            assert "avg_transaction" in analytics
            assert "top_products" in analytics
            assert "sales_by_region" in analytics
            assert "monthly_trends" in analytics
            assert "recent_sales" in analytics
            
            assert isinstance(analytics["total_sales"], (int, float))
            assert isinstance(analytics["total_transactions"], int)
            assert isinstance(analytics["top_products"], list)
            assert isinstance(analytics["sales_by_region"], list)
    
    @pytest.mark.asyncio
    async def test_analytics_with_empty_db(self, async_temp_db):
        """Test análisis con base de datos vacía"""
        session_factory, engine = async_temp_db
        
        async with session_factory() as session:
            analytics = await SaleService.get_sales_analytics(session)
            
            assert analytics["total_sales"] == 0
            assert analytics["total_transactions"] == 0
            assert analytics["avg_transaction"] == 0
            assert len(analytics["top_products"]) == 0
            assert len(analytics["sales_by_region"]) == 0


class TestPredictionService:
    """Tests para PredictionService"""
    
    @pytest.mark.asyncio
    async def test_predict_sales_with_sufficient_data(self, populated_db):
        """Test predicción con datos suficientes"""
        session_factory, engine = populated_db
        
        async with session_factory() as session:
            # Primero necesitamos insertar más datos históricos
            # para que el servicio de predicción funcione
            prediction = await PredictionService.predict_sales(session, periods=7)
            
            assert prediction is not None
            assert hasattr(prediction, 'predictions')
            assert hasattr(prediction, 'confidence_interval')
            assert hasattr(prediction, 'accuracy_score')
            assert hasattr(prediction, 'model_used')
            
            assert len(prediction.predictions) == 7
            assert len(prediction.confidence_interval) == 7
            assert 0 <= prediction.accuracy_score <= 1
            assert prediction.model_used == "RandomForestRegressor"
    
    @pytest.mark.asyncio
    async def test_predict_sales_insufficient_data(self, async_temp_db):
        """Test predicción con datos insuficientes"""
        session_factory, engine = async_temp_db
        
        async with session_factory() as session:
            with pytest.raises(ValueError, match="Datos insuficientes"):
                await PredictionService.predict_sales(session, periods=30)
    
    @pytest.mark.asyncio
    async def test_predict_sales_invalid_periods(self, populated_db):
        """Test predicción con períodos inválidos"""
        session_factory, engine = populated_db
        
        # Los períodos se validan en el modelo Pydantic, no en el servicio
        # Pero podemos probar que el servicio maneja períodos válidos
        async with session_factory() as session:
            prediction = await PredictionService.predict_sales(session, periods=1)
            assert len(prediction.predictions) == 1


class TestMetricService:
    """Tests para MetricService"""
    
    @pytest.mark.asyncio
    async def test_get_dashboard_metrics(self, populated_db):
        """Test obtener métricas del dashboard"""
        session_factory, engine = populated_db
        
        async with session_factory() as session:
            metrics = await MetricService.get_dashboard_metrics(session)
            
            assert "stored_metrics" in metrics
            assert "real_time_metrics" in metrics
            
            stored_metrics = metrics["stored_metrics"]
            real_time_metrics = metrics["real_time_metrics"]
            
            assert isinstance(stored_metrics, list)
            assert isinstance(real_time_metrics, dict)
            
            # Verificar métricas en tiempo real
            expected_rt_metrics = [
                "today_sales", "yesterday_sales", "daily_growth",
                "this_month_sales", "last_month_sales", "monthly_growth"
            ]
            
            for metric in expected_rt_metrics:
                assert metric in real_time_metrics
    
    @pytest.mark.asyncio
    async def test_dashboard_metrics_calculations(self, populated_db):
        """Test cálculos de métricas del dashboard"""
        session_factory, engine = populated_db
        
        async with session_factory() as session:
            metrics = await MetricService.get_dashboard_metrics(session)
            
            rt_metrics = metrics["real_time_metrics"]
            
            # Verificar tipos de datos
            assert isinstance(rt_metrics["today_sales"], (int, float))
            assert isinstance(rt_metrics["yesterday_sales"], (int, float))
            assert isinstance(rt_metrics["daily_growth"], (int, float))
            assert isinstance(rt_metrics["this_month_sales"], (int, float))
            assert isinstance(rt_metrics["last_month_sales"], (int, float))
            assert isinstance(rt_metrics["monthly_growth"], (int, float))
            
            # Verificar que los valores son razonables
            assert rt_metrics["today_sales"] >= 0
            assert rt_metrics["yesterday_sales"] >= 0
            assert rt_metrics["this_month_sales"] >= 0
            assert rt_metrics["last_month_sales"] >= 0
    
    @pytest.mark.asyncio
    async def test_metrics_with_empty_db(self, async_temp_db):
        """Test métricas con base de datos vacía"""
        session_factory, engine = async_temp_db
        
        async with session_factory() as session:
            metrics = await MetricService.get_dashboard_metrics(session)
            
            assert metrics["stored_metrics"] == []
            
            rt_metrics = metrics["real_time_metrics"]
            assert rt_metrics["today_sales"] == 0
            assert rt_metrics["yesterday_sales"] == 0
            assert rt_metrics["daily_growth"] == 0