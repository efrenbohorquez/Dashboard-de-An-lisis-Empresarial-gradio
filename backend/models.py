"""
Modelos de datos para la aplicación
"""
from datetime import datetime
from typing import Optional, List
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from pydantic import BaseModel, validator

Base = declarative_base()


# Modelos SQLAlchemy (Base de datos)
class User(Base):
    """Modelo de usuario"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relaciones
    sales = relationship("Sale", back_populates="user")


class Sale(Base):
    """Modelo de venta"""
    __tablename__ = "sales"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    product_name = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    total_amount = Column(Float, nullable=False)
    sale_date = Column(DateTime, default=datetime.utcnow)
    region = Column(String, nullable=False)
    category = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relaciones
    user = relationship("User", back_populates="sales")


class Metric(Base):
    """Modelo para métricas del dashboard"""
    __tablename__ = "metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    metric_name = Column(String, nullable=False)
    metric_value = Column(Float, nullable=False)
    metric_date = Column(DateTime, default=datetime.utcnow)
    category = Column(String, nullable=False)


# Modelos Pydantic (API/Validación)
class UserBase(BaseModel):
    """Base model para Usuario"""
    username: str
    email: str
    full_name: str
    is_active: bool = True
    is_admin: bool = False
    
    @validator('email')
    def validate_email(cls, v):
        if '@' not in v:
            raise ValueError('Email inválido')
        return v.lower()


class UserCreate(UserBase):
    """Modelo para crear usuario"""
    pass


class UserUpdate(BaseModel):
    """Modelo para actualizar usuario"""
    username: Optional[str] = None
    email: Optional[str] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = None
    is_admin: Optional[bool] = None


class UserResponse(UserBase):
    """Modelo de respuesta de usuario"""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class SaleBase(BaseModel):
    """Base model para Venta"""
    user_id: int
    product_name: str
    quantity: int
    unit_price: float
    region: str
    category: str
    
    @validator('quantity')
    def validate_quantity(cls, v):
        if v <= 0:
            raise ValueError('Cantidad debe ser mayor a 0')
        return v
    
    @validator('unit_price')
    def validate_price(cls, v):
        if v <= 0:
            raise ValueError('Precio debe ser mayor a 0')
        return v


class SaleCreate(SaleBase):
    """Modelo para crear venta"""
    pass


class SaleResponse(SaleBase):
    """Modelo de respuesta de venta"""
    id: int
    total_amount: float
    sale_date: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True


class MetricResponse(BaseModel):
    """Modelo de respuesta para métricas"""
    id: int
    metric_name: str
    metric_value: float
    metric_date: datetime
    category: str
    
    class Config:
        from_attributes = True


class DashboardData(BaseModel):
    """Modelo para datos del dashboard"""
    total_sales: float
    total_transactions: int
    avg_transaction: float
    top_products: List[dict]
    sales_by_region: List[dict]
    monthly_trends: List[dict]
    recent_sales: List[SaleResponse]


class PredictionRequest(BaseModel):
    """Modelo para solicitud de predicción"""
    historical_data: List[float]
    periods: int = 30
    
    @validator('periods')
    def validate_periods(cls, v):
        if v <= 0 or v > 365:
            raise ValueError('Períodos debe estar entre 1 y 365')
        return v


class PredictionResponse(BaseModel):
    """Modelo de respuesta para predicciones"""
    predictions: List[float]
    confidence_interval: List[List[float]]
    accuracy_score: float
    model_used: str