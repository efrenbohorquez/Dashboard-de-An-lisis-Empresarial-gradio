"""
Lógica de negocio y controladores para la interfaz
"""
import asyncio
import json
from datetime import datetime
from typing import Dict, List, Any, Tuple, Optional
import pandas as pd
from config.logger import get_logger
from backend.utils import APIClient, DataValidator, cache_manager

logger = get_logger(__name__)


class DashboardController:
    """Controlador principal del dashboard"""
    
    def __init__(self):
        self.api_client = APIClient()
        self._current_user = None
        self._dashboard_cache_key = "dashboard_data"
    
    async def authenticate_user(self, username: str) -> Tuple[bool, str]:
        """Autenticar usuario"""
        try:
            if not username.strip():
                return False, "Por favor ingrese un nombre de usuario"
            
            # Simular autenticación
            response = await self.api_client.post("/api/auth/login", {"username": username})
            
            if response.get("success"):
                self._current_user = response.get("user")
                logger.info(f"Usuario autenticado: {username}")
                return True, f"Bienvenido, {username}!"
            else:
                return False, "Usuario no encontrado"
                
        except Exception as e:
            logger.error(f"Error en autenticación: {e}")
            return False, "Error de conexión con el servidor"
    
    def logout_user(self) -> str:
        """Cerrar sesión"""
        if self._current_user:
            username = self._current_user.get("username", "Usuario")
            self._current_user = None
            cache_manager.clear()
            return f"Sesión cerrada para {username}"
        return "No había sesión activa"
    
    def is_authenticated(self) -> bool:
        """Verificar si hay usuario autenticado"""
        return self._current_user is not None
    
    def get_current_user(self) -> Optional[Dict]:
        """Obtener usuario actual"""
        return self._current_user


class DataController:
    """Controlador para manejo de datos"""
    
    def __init__(self):
        self.api_client = APIClient()
    
    async def get_dashboard_data(self, force_refresh: bool = False) -> Dict[str, Any]:
        """Obtener datos del dashboard"""
        try:
            cache_key = "dashboard_data"
            
            # Intentar obtener del caché
            if not force_refresh:
                cached_data = cache_manager.get(cache_key, max_age_seconds=300)  # 5 minutos
                if cached_data:
                    logger.info("Datos obtenidos del caché")
                    return cached_data
            
            logger.info("Obteniendo datos frescos del servidor...")
            response = await self.api_client.get("/api/dashboard")
            
            if "error" not in response:
                cache_manager.set(cache_key, response)
                return response
            else:
                # Datos de fallback en caso de error
                return self._get_fallback_data()
                
        except Exception as e:
            logger.error(f"Error al obtener datos del dashboard: {e}")
            return self._get_fallback_data()
    
    def _get_fallback_data(self) -> Dict[str, Any]:
        """Datos de respaldo cuando el API falla"""
        return {
            "total_sales": 0,
            "total_transactions": 0,
            "avg_transaction": 0,
            "top_products": [],
            "sales_by_region": [],
            "monthly_trends": [],
            "recent_sales": []
        }
    
    async def create_sale(self, sale_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Crear nueva venta"""
        try:
            # Validar datos
            validation = DataValidator.validate_sale_data(sale_data)
            if not validation["valid"]:
                return False, f"Datos inválidos: {', '.join(validation['errors'])}"
            
            response = await self.api_client.post("/api/sales", sale_data)
            
            if response.get("success"):
                # Limpiar caché para forzar actualización
                cache_manager.delete("dashboard_data")
                return True, "Venta registrada correctamente"
            else:
                return False, response.get("error", "Error desconocido")
                
        except Exception as e:
            logger.error(f"Error al crear venta: {e}")
            return False, f"Error: {str(e)}"
    
    async def get_users_list(self) -> List[Dict[str, Any]]:
        """Obtener lista de usuarios para formularios"""
        try:
            response = await self.api_client.get("/api/users")
            
            if "error" not in response:
                return response.get("users", [])
            else:
                return []
                
        except Exception as e:
            logger.error(f"Error al obtener usuarios: {e}")
            return []


class AnalyticsController:
    """Controlador para análisis y métricas"""
    
    def __init__(self):
        self.api_client = APIClient()
    
    async def get_sales_analytics(self) -> Dict[str, Any]:
        """Obtener análisis de ventas"""
        try:
            response = await self.api_client.get("/api/analytics/sales")
            return response if "error" not in response else {}
            
        except Exception as e:
            logger.error(f"Error al obtener análisis: {e}")
            return {}
    
    async def generate_predictions(self, periods: int = 30) -> Dict[str, Any]:
        """Generar predicciones"""
        try:
            response = await self.api_client.post("/api/predictions", {"periods": periods})
            return response if "error" not in response else {}
            
        except Exception as e:
            logger.error(f"Error al generar predicciones: {e}")
            return {}
    
    def calculate_kpis(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calcular KPIs principales"""
        try:
            total_sales = data.get("total_sales", 0)
            total_transactions = data.get("total_transactions", 0)
            monthly_trends = data.get("monthly_trends", [])
            
            # KPI básicos
            kpis = {
                "total_revenue": total_sales,
                "transaction_count": total_transactions,
                "avg_transaction_value": total_sales / total_transactions if total_transactions > 0 else 0,
            }
            
            # Crecimiento mensual
            if len(monthly_trends) >= 2:
                current_month = monthly_trends[-1]["revenue"]
                previous_month = monthly_trends[-2]["revenue"]
                monthly_growth = ((current_month - previous_month) / previous_month * 100) if previous_month > 0 else 0
                kpis["monthly_growth"] = monthly_growth
            else:
                kpis["monthly_growth"] = 0
            
            # Top performing region
            regions = data.get("sales_by_region", [])
            if regions:
                top_region = max(regions, key=lambda x: x.get("revenue", 0))
                kpis["top_region"] = top_region.get("region", "N/A")
                kpis["top_region_revenue"] = top_region.get("revenue", 0)
            
            return kpis
            
        except Exception as e:
            logger.error(f"Error al calcular KPIs: {e}")
            return {}


class UIController:
    """Controlador para lógica de interfaz"""
    
    def __init__(self):
        self.data_controller = DataController()
        self.analytics_controller = AnalyticsController()
        self.dashboard_controller = DashboardController()
    
    async def refresh_dashboard(self) -> Tuple[Dict, str]:
        """Refrescar datos del dashboard"""
        try:
            data = await self.data_controller.get_dashboard_data(force_refresh=True)
            kpis = self.analytics_controller.calculate_kpis(data)
            
            combined_data = {**data, **kpis}
            
            return combined_data, f"Dashboard actualizado a las {datetime.now().strftime('%H:%M:%S')}"
            
        except Exception as e:
            logger.error(f"Error al refrescar dashboard: {e}")
            return {}, f"Error al actualizar: {str(e)}"
    
    async def handle_sale_submission(
        self, 
        user_id: int, 
        product: str, 
        quantity: int, 
        price: float, 
        region: str, 
        category: str
    ) -> Tuple[str, Dict]:
        """Manejar envío de formulario de venta"""
        try:
            if not all([user_id, product, quantity, price, region, category]):
                return "Error: Todos los campos son requeridos", {}
            
            sale_data = {
                "user_id": user_id,
                "product_name": product,
                "quantity": quantity,
                "unit_price": price,
                "region": region,
                "category": category
            }
            
            success, message = await self.data_controller.create_sale(sale_data)
            
            if success:
                # Obtener datos actualizados
                updated_data = await self.data_controller.get_dashboard_data(force_refresh=True)
                return f"✅ {message}", updated_data
            else:
                return f"❌ {message}", {}
                
        except Exception as e:
            logger.error(f"Error en envío de venta: {e}")
            return f"Error inesperado: {str(e)}", {}
    
    async def handle_prediction_request(self, periods: int) -> Tuple[Dict, str]:
        """Manejar solicitud de predicción"""
        try:
            if periods < 1 or periods > 365:
                return {}, "Error: Los períodos deben estar entre 1 y 365"
            
            predictions = await self.analytics_controller.generate_predictions(periods)
            
            if predictions:
                return predictions, f"Predicción generada para {periods} períodos"
            else:
                return {}, "Error al generar predicción"
                
        except Exception as e:
            logger.error(f"Error en predicción: {e}")
            return {}, f"Error: {str(e)}"
    
    def format_currency(self, amount: float) -> str:
        """Formatear cantidad como moneda"""
        if amount >= 1_000_000:
            return f"${amount/1_000_000:.1f}M"
        elif amount >= 1_000:
            return f"${amount/1_000:.1f}K"
        else:
            return f"${amount:,.0f}"
    
    def format_percentage(self, value: float) -> str:
        """Formatear porcentaje"""
        return f"{value:+.1f}%"
    
    def get_status_color(self, value: float) -> str:
        """Obtener color según el valor"""
        if value > 0:
            return "green"
        elif value < 0:
            return "red"
        else:
            return "gray"


# Instancias globales de controladores
dashboard_controller = DashboardController()
data_controller = DataController()
analytics_controller = AnalyticsController()
ui_controller = UIController()