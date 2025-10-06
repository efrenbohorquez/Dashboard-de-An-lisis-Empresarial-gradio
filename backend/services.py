"""
Servicios de lógica de negocio
"""
import asyncio
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, desc, and_
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from config.logger import get_logger
from .models import User, Sale, Metric, UserCreate, SaleCreate, DashboardData, PredictionResponse

logger = get_logger(__name__)


class UserService:
    """Servicio para gestión de usuarios"""
    
    @staticmethod
    async def create_user(session: AsyncSession, user_data: UserCreate) -> User:
        """Crear nuevo usuario"""
        try:
            logger.info(f"Creando usuario: {user_data.username}")
            
            user = User(**user_data.dict())
            session.add(user)
            await session.commit()
            await session.refresh(user)
            
            logger.info(f"Usuario creado con ID: {user.id}")
            return user
            
        except Exception as e:
            logger.error(f"Error al crear usuario: {e}")
            await session.rollback()
            raise
    
    @staticmethod
    async def get_users(session: AsyncSession, skip: int = 0, limit: int = 100) -> List[User]:
        """Obtener lista de usuarios"""
        try:
            result = await session.execute(
                "SELECT * FROM users ORDER BY created_at DESC LIMIT ? OFFSET ?",
                (limit, skip)
            )
            return result.fetchall()
            
        except Exception as e:
            logger.error(f"Error al obtener usuarios: {e}")
            raise
    
    @staticmethod
    async def get_user_by_id(session: AsyncSession, user_id: int) -> Optional[User]:
        """Obtener usuario por ID"""
        try:
            user = await session.get(User, user_id)
            return user
            
        except Exception as e:
            logger.error(f"Error al obtener usuario {user_id}: {e}")
            raise


class SaleService:
    """Servicio para gestión de ventas"""
    
    @staticmethod
    async def create_sale(session: AsyncSession, sale_data: SaleCreate) -> Sale:
        """Crear nueva venta"""
        try:
            logger.info(f"Creando venta para producto: {sale_data.product_name}")
            
            # Calcular total
            total_amount = sale_data.quantity * sale_data.unit_price
            
            sale = Sale(
                **sale_data.dict(),
                total_amount=total_amount
            )
            
            session.add(sale)
            await session.commit()
            await session.refresh(sale)
            
            logger.info(f"Venta creada con ID: {sale.id}")
            return sale
            
        except Exception as e:
            logger.error(f"Error al crear venta: {e}")
            await session.rollback()
            raise
    
    @staticmethod
    async def get_sales_analytics(session: AsyncSession) -> Dict[str, Any]:
        """Obtener análisis de ventas"""
        try:
            logger.info("Generando análisis de ventas")
            
            # Ventas totales
            result = await session.execute("SELECT SUM(total_amount) FROM sales")
            total_sales = result.scalar() or 0
            
            # Número de transacciones
            result = await session.execute("SELECT COUNT(*) FROM sales")
            total_transactions = result.scalar() or 0
            
            # Promedio por transacción
            avg_transaction = total_sales / total_transactions if total_transactions > 0 else 0
            
            # Top productos
            result = await session.execute("""
                SELECT product_name, SUM(total_amount) as revenue, COUNT(*) as count
                FROM sales 
                GROUP BY product_name 
                ORDER BY revenue DESC 
                LIMIT 10
            """)
            top_products = [
                {"product": row[0], "revenue": row[1], "count": row[2]}
                for row in result.fetchall()
            ]
            
            # Ventas por región
            result = await session.execute("""
                SELECT region, SUM(total_amount) as revenue
                FROM sales 
                GROUP BY region 
                ORDER BY revenue DESC
            """)
            sales_by_region = [
                {"region": row[0], "revenue": row[1]}
                for row in result.fetchall()
            ]
            
            # Tendencias mensuales (últimos 12 meses)
            result = await session.execute("""
                SELECT 
                    strftime('%Y-%m', sale_date) as month,
                    SUM(total_amount) as revenue,
                    COUNT(*) as transactions
                FROM sales 
                WHERE sale_date >= date('now', '-12 months')
                GROUP BY strftime('%Y-%m', sale_date)
                ORDER BY month
            """)
            monthly_trends = [
                {"month": row[0], "revenue": row[1], "transactions": row[2]}
                for row in result.fetchall()
            ]
            
            # Ventas recientes
            result = await session.execute("""
                SELECT s.*, u.full_name as user_name
                FROM sales s
                LEFT JOIN users u ON s.user_id = u.id
                ORDER BY s.sale_date DESC
                LIMIT 10
            """)
            recent_sales = result.fetchall()
            
            analytics = {
                "total_sales": total_sales,
                "total_transactions": total_transactions,
                "avg_transaction": avg_transaction,
                "top_products": top_products,
                "sales_by_region": sales_by_region,
                "monthly_trends": monthly_trends,
                "recent_sales": recent_sales
            }
            
            logger.info("Análisis de ventas generado correctamente")
            return analytics
            
        except Exception as e:
            logger.error(f"Error al generar análisis de ventas: {e}")
            raise


class PredictionService:
    """Servicio para predicciones con ML"""
    
    @staticmethod
    async def predict_sales(
        session: AsyncSession, 
        periods: int = 30
    ) -> PredictionResponse:
        """Predecir ventas futuras"""
        try:
            logger.info(f"Generando predicción para {periods} períodos")
            
            # Obtener datos históricos
            result = await session.execute("""
                SELECT 
                    DATE(sale_date) as date,
                    SUM(total_amount) as daily_sales
                FROM sales 
                WHERE sale_date >= date('now', '-365 days')
                GROUP BY DATE(sale_date)
                ORDER BY date
            """)
            
            historical_data = result.fetchall()
            
            if len(historical_data) < 30:
                raise ValueError("Datos insuficientes para predicción")
            
            # Preparar datos para el modelo
            df = pd.DataFrame(historical_data, columns=['date', 'sales'])
            df['date'] = pd.to_datetime(df['date'])
            df = df.set_index('date').resample('D').sum().fillna(0)
            
            # Características temporales
            df['day_of_week'] = df.index.dayofweek
            df['day_of_month'] = df.index.day
            df['month'] = df.index.month
            df['quarter'] = df.index.quarter
            
            # Media móvil
            df['ma_7'] = df['sales'].rolling(7).mean()
            df['ma_30'] = df['sales'].rolling(30).mean()
            
            # Lag features
            df['lag_1'] = df['sales'].shift(1)
            df['lag_7'] = df['sales'].shift(7)
            df['lag_30'] = df['sales'].shift(30)
            
            # Eliminar NaN
            df = df.dropna()
            
            # Preparar X e y
            feature_cols = ['day_of_week', 'day_of_month', 'month', 'quarter', 
                           'ma_7', 'ma_30', 'lag_1', 'lag_7', 'lag_30']
            X = df[feature_cols]
            y = df['sales']
            
            # Dividir en train/test
            split_idx = int(len(df) * 0.8)
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            # Entrenar modelo
            model = RandomForestRegressor(
                n_estimators=100,
                random_state=42,
                n_jobs=-1
            )
            model.fit(X_train, y_train)
            
            # Evaluar modelo
            y_pred_test = model.predict(X_test)
            accuracy = 1 - (mean_absolute_error(y_test, y_pred_test) / y_test.mean())
            accuracy = max(0, min(1, accuracy))  # Limitar entre 0 y 1
            
            # Generar predicciones futuras
            predictions = []
            confidence_intervals = []
            
            last_row = df.iloc[-1].copy()
            current_date = df.index[-1]
            
            for i in range(periods):
                current_date += timedelta(days=1)
                
                # Actualizar características temporales
                last_row['day_of_week'] = current_date.dayofweek
                last_row['day_of_month'] = current_date.day
                last_row['month'] = current_date.month
                last_row['quarter'] = (current_date.month - 1) // 3 + 1
                
                # Predicción
                X_pred = last_row[feature_cols].values.reshape(1, -1)
                pred = model.predict(X_pred)[0]
                predictions.append(max(0, pred))  # No ventas negativas
                
                # Intervalo de confianza (simulado)
                std_error = pred * 0.1  # 10% de error estándar
                ci_lower = max(0, pred - 1.96 * std_error)
                ci_upper = pred + 1.96 * std_error
                confidence_intervals.append([ci_lower, ci_upper])
                
                # Actualizar lags para próxima predicción
                last_row['lag_30'] = last_row['lag_7']
                last_row['lag_7'] = last_row['lag_1']
                last_row['lag_1'] = pred
                
                # Actualizar medias móviles (simplificado)
                last_row['ma_7'] = (last_row['ma_7'] * 6 + pred) / 7
                last_row['ma_30'] = (last_row['ma_30'] * 29 + pred) / 30
            
            response = PredictionResponse(
                predictions=predictions,
                confidence_interval=confidence_intervals,
                accuracy_score=accuracy,
                model_used="RandomForestRegressor"
            )
            
            logger.info(f"Predicción generada con precisión: {accuracy:.3f}")
            return response
            
        except Exception as e:
            logger.error(f"Error al generar predicción: {e}")
            raise


class MetricService:
    """Servicio para métricas del dashboard"""
    
    @staticmethod
    async def get_dashboard_metrics(session: AsyncSession) -> Dict[str, Any]:
        """Obtener métricas principales del dashboard"""
        try:
            logger.info("Obteniendo métricas del dashboard")
            
            # Métricas básicas
            result = await session.execute("SELECT * FROM metrics")
            metrics = result.fetchall()
            
            # Métricas calculadas en tiempo real
            now = datetime.utcnow()
            today = now.date()
            yesterday = today - timedelta(days=1)
            this_month = now.replace(day=1)
            last_month = (this_month - timedelta(days=1)).replace(day=1)
            
            # Ventas de hoy vs ayer
            result = await session.execute("""
                SELECT 
                    DATE(sale_date) as date,
                    SUM(total_amount) as daily_total
                FROM sales 
                WHERE DATE(sale_date) IN (?, ?)
                GROUP BY DATE(sale_date)
            """, (str(today), str(yesterday)))
            
            daily_sales = {row[0]: row[1] for row in result.fetchall()}
            
            # Crecimiento diario
            today_sales = daily_sales.get(str(today), 0)
            yesterday_sales = daily_sales.get(str(yesterday), 0)
            daily_growth = ((today_sales - yesterday_sales) / yesterday_sales * 100) if yesterday_sales > 0 else 0
            
            # Ventas este mes vs mes anterior
            result = await session.execute("""
                SELECT 
                    SUM(CASE WHEN sale_date >= ? THEN total_amount ELSE 0 END) as this_month,
                    SUM(CASE WHEN sale_date >= ? AND sale_date < ? THEN total_amount ELSE 0 END) as last_month
                FROM sales
            """, (str(this_month), str(last_month), str(this_month)))
            
            month_data = result.fetchone()
            this_month_sales = month_data[0] or 0
            last_month_sales = month_data[1] or 0
            monthly_growth = ((this_month_sales - last_month_sales) / last_month_sales * 100) if last_month_sales > 0 else 0
            
            dashboard_metrics = {
                "stored_metrics": [{"name": row[1], "value": row[2], "category": row[4]} for row in metrics],
                "real_time_metrics": {
                    "today_sales": today_sales,
                    "yesterday_sales": yesterday_sales,
                    "daily_growth": daily_growth,
                    "this_month_sales": this_month_sales,
                    "last_month_sales": last_month_sales,
                    "monthly_growth": monthly_growth
                }
            }
            
            logger.info("Métricas del dashboard obtenidas correctamente")
            return dashboard_metrics
            
        except Exception as e:
            logger.error(f"Error al obtener métricas del dashboard: {e}")
            raise