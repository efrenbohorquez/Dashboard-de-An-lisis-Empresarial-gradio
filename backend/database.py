"""
Configuración y conexión a la base de datos
"""
import asyncio
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from config.settings import settings
from config.logger import get_logger
from .models import Base

logger = get_logger(__name__)

# Motor sincrónico
engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    pool_recycle=3600
)

# Sesión sincrónica
SessionLocal = sessionmaker(
    autocommit=False, 
    autoflush=False, 
    bind=engine
)

# Motor asíncrono (para Reflex)
async_engine = create_async_engine(
    settings.DATABASE_URL.replace("sqlite://", "sqlite+aiosqlite://"),
    echo=settings.DEBUG,
    pool_pre_ping=True
)

# Sesión asíncrona
AsyncSessionLocal = sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    autocommit=False,
    autoflush=False
)


async def init_db():
    """Inicializar base de datos"""
    try:
        logger.info("Inicializando base de datos...")
        
        # Crear tablas si no existen
        async with async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        logger.info("Base de datos inicializada correctamente")
        
        # Insertar datos de prueba si la base está vacía
        await insert_sample_data()
        
    except Exception as e:
        logger.error(f"Error al inicializar base de datos: {e}")
        raise


async def get_async_session():
    """Obtener sesión de base de datos asíncrona"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"Error en sesión de base de datos: {e}")
            await session.rollback()
            raise
        finally:
            await session.close()


def get_session():
    """Obtener sesión de base de datos sincrónica"""
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Error en sesión de base de datos: {e}")
        db.rollback()
        raise
    finally:
        db.close()


async def insert_sample_data():
    """Insertar datos de muestra"""
    from .models import User, Sale, Metric
    from datetime import datetime, timedelta
    import random
    
    try:
        async with AsyncSessionLocal() as session:
            # Verificar si ya existen datos
            result = await session.execute("SELECT COUNT(*) FROM users")
            count = result.scalar()
            
            if count > 0:
                logger.info("Los datos de muestra ya existen")
                return
            
            logger.info("Insertando datos de muestra...")
            
            # Usuarios de muestra
            users_data = [
                {"username": "admin", "email": "admin@empresa.com", "full_name": "Administrador", "is_admin": True},
                {"username": "vendedor1", "email": "vendedor1@empresa.com", "full_name": "Juan Pérez"},
                {"username": "vendedor2", "email": "vendedor2@empresa.com", "full_name": "María García"},
                {"username": "vendedor3", "email": "vendedor3@empresa.com", "full_name": "Carlos López"},
                {"username": "analista", "email": "analista@empresa.com", "full_name": "Ana Martín"}
            ]
            
            users = []
            for user_data in users_data:
                user = User(**user_data)
                session.add(user)
                users.append(user)
            
            await session.commit()
            
            # Ventas de muestra (últimos 90 días)
            products = ["Laptop", "Mouse", "Teclado", "Monitor", "Tablet", "Smartphone", "Audífonos", "Webcam"]
            regions = ["Norte", "Sur", "Este", "Oeste", "Centro"]
            categories = ["Electrónicos", "Computadoras", "Accesorios", "Móviles"]
            
            for _ in range(200):
                sale_date = datetime.utcnow() - timedelta(days=random.randint(0, 90))
                quantity = random.randint(1, 10)
                unit_price = round(random.uniform(50, 1500), 2)
                
                sale = Sale(
                    user_id=random.choice(users).id,
                    product_name=random.choice(products),
                    quantity=quantity,
                    unit_price=unit_price,
                    total_amount=quantity * unit_price,
                    sale_date=sale_date,
                    region=random.choice(regions),
                    category=random.choice(categories)
                )
                session.add(sale)
            
            # Métricas de muestra
            metrics_data = [
                {"metric_name": "conversion_rate", "metric_value": 0.15, "category": "marketing"},
                {"metric_name": "customer_satisfaction", "metric_value": 4.2, "category": "customer"},
                {"metric_name": "avg_response_time", "metric_value": 2.5, "category": "performance"},
                {"metric_name": "monthly_growth", "metric_value": 12.5, "category": "business"}
            ]
            
            for metric_data in metrics_data:
                metric = Metric(**metric_data)
                session.add(metric)
            
            await session.commit()
            logger.info("Datos de muestra insertados correctamente")
            
    except Exception as e:
        logger.error(f"Error al insertar datos de muestra: {e}")
        raise