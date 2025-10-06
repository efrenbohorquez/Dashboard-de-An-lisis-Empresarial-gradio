"""
API endpoints con Reflex
"""
import reflex as rx
from typing import List, Optional, Dict, Any
from datetime import datetime
import json
from config.logger import get_logger
from .database import get_async_session, AsyncSessionLocal
from .services import UserService, SaleService, PredictionService, MetricService
from .models import UserCreate, SaleCreate, UserResponse, SaleResponse, PredictionRequest

logger = get_logger(__name__)


class APIState(rx.State):
    """Estado global de la API"""
    
    # Estado de carga
    loading: bool = False
    error_message: str = ""
    success_message: str = ""
    
    # Datos del dashboard
    dashboard_data: Dict[str, Any] = {}
    users: List[Dict] = []
    sales: List[Dict] = []
    predictions: List[float] = []
    
    async def set_loading(self, status: bool):
        """Establecer estado de carga"""
        self.loading = status
    
    async def set_error(self, message: str):
        """Establecer mensaje de error"""
        self.error_message = message
        self.success_message = ""
        logger.error(f"API Error: {message}")
    
    async def set_success(self, message: str):
        """Establecer mensaje de éxito"""
        self.success_message = message
        self.error_message = ""
        logger.info(f"API Success: {message}")
    
    async def clear_messages(self):
        """Limpiar mensajes"""
        self.error_message = ""
        self.success_message = ""


class UserAPI(APIState):
    """API para gestión de usuarios"""
    
    async def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Crear nuevo usuario"""
        try:
            await self.set_loading(True)
            await self.clear_messages()
            
            async with AsyncSessionLocal() as session:
                user_create = UserCreate(**user_data)
                user = await UserService.create_user(session, user_create)
                
                await self.set_success(f"Usuario {user.username} creado correctamente")
                await self.load_users()  # Recargar lista
                
                return {"success": True, "user_id": user.id}
                
        except Exception as e:
            await self.set_error(f"Error al crear usuario: {str(e)}")
            return {"success": False, "error": str(e)}
        finally:
            await self.set_loading(False)
    
    async def load_users(self) -> List[Dict]:
        """Cargar lista de usuarios"""
        try:
            await self.set_loading(True)
            
            async with AsyncSessionLocal() as session:
                users = await UserService.get_users(session)
                
                self.users = [
                    {
                        "id": user[0],
                        "username": user[1],
                        "email": user[2],
                        "full_name": user[3],
                        "is_active": user[4],
                        "is_admin": user[5],
                        "created_at": user[6]
                    }
                    for user in users
                ]
                
                return self.users
                
        except Exception as e:
            await self.set_error(f"Error al cargar usuarios: {str(e)}")
            return []
        finally:
            await self.set_loading(False)
    
    async def get_user_by_id(self, user_id: int) -> Dict[str, Any]:
        """Obtener usuario por ID"""
        try:
            async with AsyncSessionLocal() as session:
                user = await UserService.get_user_by_id(session, user_id)
                
                if user:
                    return {
                        "id": user.id,
                        "username": user.username,
                        "email": user.email,
                        "full_name": user.full_name,
                        "is_active": user.is_active,
                        "is_admin": user.is_admin,
                        "created_at": user.created_at
                    }
                else:
                    return {}
                    
        except Exception as e:
            await self.set_error(f"Error al obtener usuario: {str(e)}")
            return {}


class SalesAPI(APIState):
    """API para gestión de ventas"""
    
    async def create_sale(self, sale_data: Dict[str, Any]) -> Dict[str, Any]:
        """Crear nueva venta"""
        try:
            await self.set_loading(True)
            await self.clear_messages()
            
            async with AsyncSessionLocal() as session:
                sale_create = SaleCreate(**sale_data)
                sale = await SaleService.create_sale(session, sale_create)
                
                await self.set_success(f"Venta registrada correctamente")
                await self.load_dashboard_data()  # Actualizar dashboard
                
                return {"success": True, "sale_id": sale.id}
                
        except Exception as e:
            await self.set_error(f"Error al crear venta: {str(e)}")
            return {"success": False, "error": str(e)}
        finally:
            await self.set_loading(False)
    
    async def load_dashboard_data(self) -> Dict[str, Any]:
        """Cargar datos del dashboard"""
        try:
            await self.set_loading(True)
            
            async with AsyncSessionLocal() as session:
                # Análisis de ventas
                sales_analytics = await SaleService.get_sales_analytics(session)
                
                # Métricas del dashboard
                metrics = await MetricService.get_dashboard_metrics(session)
                
                self.dashboard_data = {
                    **sales_analytics,
                    "metrics": metrics
                }
                
                return self.dashboard_data
                
        except Exception as e:
            await self.set_error(f"Error al cargar datos del dashboard: {str(e)}")
            return {}
        finally:
            await self.set_loading(False)
    
    async def get_sales_analytics(self) -> Dict[str, Any]:
        """Obtener análisis de ventas"""
        try:
            async with AsyncSessionLocal() as session:
                return await SaleService.get_sales_analytics(session)
        except Exception as e:
            await self.set_error(f"Error al obtener análisis: {str(e)}")
            return {}


class PredictionAPI(APIState):
    """API para predicciones"""
    
    async def generate_prediction(self, periods: int = 30) -> Dict[str, Any]:
        """Generar predicción de ventas"""
        try:
            await self.set_loading(True)
            await self.clear_messages()
            
            async with AsyncSessionLocal() as session:
                prediction = await PredictionService.predict_sales(session, periods)
                
                self.predictions = prediction.predictions
                
                await self.set_success(f"Predicción generada para {periods} períodos")
                
                return {
                    "success": True,
                    "predictions": prediction.predictions,
                    "confidence_interval": prediction.confidence_interval,
                    "accuracy_score": prediction.accuracy_score,
                    "model_used": prediction.model_used
                }
                
        except Exception as e:
            await self.set_error(f"Error al generar predicción: {str(e)}")
            return {"success": False, "error": str(e)}
        finally:
            await self.set_loading(False)


# Estado unificado para toda la aplicación
class AppState(UserAPI, SalesAPI, PredictionAPI):
    """Estado principal de la aplicación"""
    
    # Estado de autenticación (simplificado)
    is_authenticated: bool = False
    current_user: Dict[str, Any] = {}
    
    async def login(self, username: str) -> bool:
        """Login simplificado (solo para demo)"""
        try:
            async with AsyncSessionLocal() as session:
                result = await session.execute(
                    "SELECT * FROM users WHERE username = ? AND is_active = 1",
                    (username,)
                )
                user_data = result.fetchone()
                
                if user_data:
                    self.is_authenticated = True
                    self.current_user = {
                        "id": user_data[0],
                        "username": user_data[1],
                        "email": user_data[2],
                        "full_name": user_data[3],
                        "is_admin": user_data[5]
                    }
                    await self.set_success(f"Bienvenido, {self.current_user['full_name']}")
                    return True
                else:
                    await self.set_error("Usuario no encontrado o inactivo")
                    return False
                    
        except Exception as e:
            await self.set_error(f"Error de autenticación: {str(e)}")
            return False
    
    async def logout(self):
        """Cerrar sesión"""
        self.is_authenticated = False
        self.current_user = {}
        await self.set_success("Sesión cerrada correctamente")


# Páginas de la aplicación Reflex
@rx.page(route="/", title="Dashboard")
def index() -> rx.Component:
    """Página principal del dashboard"""
    return rx.vstack(
        rx.heading("Dashboard de Análisis Empresarial", size="9"),
        rx.text("Backend API con Reflex - Estado: Activo"),
        rx.divider(),
        
        # Indicadores de estado
        rx.cond(
            AppState.loading,
            rx.spinner(loading=True),
            rx.text("✅ Sistema operativo")
        ),
        
        # Mensajes
        rx.cond(
            AppState.error_message != "",
            rx.callout(
                AppState.error_message,
                icon="triangle_alert",
                color_scheme="red",
            )
        ),
        
        rx.cond(
            AppState.success_message != "",
            rx.callout(
                AppState.success_message,
                icon="check",
                color_scheme="green",
            )
        ),
        
        # Información del sistema
        rx.card(
            rx.vstack(
                rx.heading("Estado del Sistema", size="6"),
                rx.hstack(
                    rx.badge("Backend: Reflex", color_scheme="blue"),
                    rx.badge("Base de datos: SQLite", color_scheme="green"),
                    rx.badge("ML: scikit-learn", color_scheme="purple"),
                ),
                rx.text(f"Tiempo de inicio: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"),
                spacing="3"
            )
        ),
        
        spacing="4",
        align="center",
        min_height="100vh",
        padding="2rem"
    )


@rx.page(route="/api/health", title="Health Check")
def health_check() -> rx.Component:
    """Endpoint de health check"""
    return rx.json(
        {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "version": "1.0.0"
        }
    )