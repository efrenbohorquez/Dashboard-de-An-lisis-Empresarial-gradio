"""
Utilidades y funciones auxiliares
"""
import json
import hashlib
from datetime import datetime
from typing import Any, Dict, List, Optional
from decimal import Decimal
import pandas as pd
import requests
from config.logger import get_logger

logger = get_logger(__name__)


class DateTimeEncoder(json.JSONEncoder):
    """Encoder JSON personalizado para fechas y decimales"""
    
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


class APIClient:
    """Cliente para comunicación entre frontend y backend"""
    
    def __init__(self, base_url: str = "http://localhost:3000"):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json"
        })
    
    async def get(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Realizar petición GET"""
        try:
            url = f"{self.base_url}{endpoint}"
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
            
        except requests.RequestException as e:
            logger.error(f"Error en GET {endpoint}: {e}")
            return {"error": str(e)}
    
    async def post(self, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Realizar petición POST"""
        try:
            url = f"{self.base_url}{endpoint}"
            json_data = json.dumps(data, cls=DateTimeEncoder)
            response = self.session.post(url, data=json_data, timeout=30)
            response.raise_for_status()
            return response.json()
            
        except requests.RequestException as e:
            logger.error(f"Error en POST {endpoint}: {e}")
            return {"error": str(e)}
    
    def close(self):
        """Cerrar sesión HTTP"""
        self.session.close()


class DataValidator:
    """Validador de datos"""
    
    @staticmethod
    def validate_user_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validar datos de usuario"""
        errors = []
        
        # Campos requeridos
        required_fields = ["username", "email", "full_name"]
        for field in required_fields:
            if not data.get(field):
                errors.append(f"Campo {field} es requerido")
        
        # Validar email
        if data.get("email") and "@" not in data["email"]:
            errors.append("Email inválido")
        
        # Validar username
        username = data.get("username", "")
        if len(username) < 3:
            errors.append("Username debe tener al menos 3 caracteres")
        
        return {"valid": len(errors) == 0, "errors": errors}
    
    @staticmethod
    def validate_sale_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """Validar datos de venta"""
        errors = []
        
        # Campos requeridos
        required_fields = ["user_id", "product_name", "quantity", "unit_price", "region", "category"]
        for field in required_fields:
            if not data.get(field):
                errors.append(f"Campo {field} es requerido")
        
        # Validar números positivos
        if data.get("quantity", 0) <= 0:
            errors.append("Cantidad debe ser mayor a 0")
        
        if data.get("unit_price", 0) <= 0:
            errors.append("Precio unitario debe ser mayor a 0")
        
        return {"valid": len(errors) == 0, "errors": errors}


class DataProcessor:
    """Procesador de datos para análisis"""
    
    @staticmethod
    def process_sales_data(sales_data: List[Dict]) -> Dict[str, Any]:
        """Procesar datos de ventas para análisis"""
        try:
            if not sales_data:
                return {
                    "total_revenue": 0,
                    "total_transactions": 0,
                    "avg_transaction": 0,
                    "trends": []
                }
            
            df = pd.DataFrame(sales_data)
            
            # Métricas básicas
            total_revenue = df['total_amount'].sum()
            total_transactions = len(df)
            avg_transaction = df['total_amount'].mean()
            
            # Tendencias por fecha
            if 'sale_date' in df.columns:
                df['sale_date'] = pd.to_datetime(df['sale_date'])
                daily_trends = df.groupby(df['sale_date'].dt.date)['total_amount'].sum()
                trends = [
                    {"date": str(date), "amount": float(amount)}
                    for date, amount in daily_trends.items()
                ]
            else:
                trends = []
            
            return {
                "total_revenue": float(total_revenue),
                "total_transactions": total_transactions,
                "avg_transaction": float(avg_transaction),
                "trends": trends
            }
            
        except Exception as e:
            logger.error(f"Error al procesar datos de ventas: {e}")
            return {"error": str(e)}
    
    @staticmethod
    def generate_report_data(analytics: Dict[str, Any]) -> Dict[str, Any]:
        """Generar datos para reportes"""
        try:
            report = {
                "summary": {
                    "total_sales": analytics.get("total_sales", 0),
                    "total_transactions": analytics.get("total_transactions", 0),
                    "avg_transaction": analytics.get("avg_transaction", 0)
                },
                "top_performers": {
                    "products": analytics.get("top_products", [])[:5],
                    "regions": analytics.get("sales_by_region", [])[:5]
                },
                "trends": analytics.get("monthly_trends", []),
                "generated_at": datetime.now().isoformat()
            }
            
            return report
            
        except Exception as e:
            logger.error(f"Error al generar reporte: {e}")
            return {"error": str(e)}


class CacheManager:
    """Gestor de caché simple"""
    
    def __init__(self):
        self._cache = {}
        self._timestamps = {}
    
    def get(self, key: str, max_age_seconds: int = 3600) -> Optional[Any]:
        """Obtener valor del caché"""
        if key not in self._cache:
            return None
        
        # Verificar si ha expirado
        timestamp = self._timestamps.get(key)
        if timestamp:
            age = (datetime.now() - timestamp).total_seconds()
            if age > max_age_seconds:
                self.delete(key)
                return None
        
        return self._cache[key]
    
    def set(self, key: str, value: Any) -> None:
        """Establecer valor en caché"""
        self._cache[key] = value
        self._timestamps[key] = datetime.now()
    
    def delete(self, key: str) -> None:
        """Eliminar valor del caché"""
        self._cache.pop(key, None)
        self._timestamps.pop(key, None)
    
    def clear(self) -> None:
        """Limpiar todo el caché"""
        self._cache.clear()
        self._timestamps.clear()


class SecurityUtils:
    """Utilidades de seguridad"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hashear contraseña (simplificado para demo)"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    @staticmethod
    def verify_password(password: str, hashed: str) -> bool:
        """Verificar contraseña"""
        return SecurityUtils.hash_password(password) == hashed
    
    @staticmethod
    def sanitize_input(text: str) -> str:
        """Sanitizar entrada de usuario"""
        if not isinstance(text, str):
            return ""
        
        # Remover caracteres peligrosos
        dangerous_chars = ["<", ">", "&", "\"", "'", "/", "\\"]
        for char in dangerous_chars:
            text = text.replace(char, "")
        
        return text.strip()


# Instancias globales
cache_manager = CacheManager()
api_client = APIClient()