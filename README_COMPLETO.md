# 📊 Dashboard de Análisis Empresarial

[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](https://python.org)
[![Gradio](https://img.shields.io/badge/gradio-5.x-orange.svg)](https://gradio.app/)
[![SQLite](https://img.shields.io/badge/database-sqlite-green.svg)](https://sqlite.org/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![GitHub Issues](https://img.shields.io/github/issues/efrenbohorquez/Dashboard-de-An-lisis-Empresarial-gradio.svg)](https://github.com/efrenbohorquez/Dashboard-de-An-lisis-Empresarial-gradio/issues)
[![GitHub Stars](https://img.shields.io/github/stars/efrenbohorquez/Dashboard-de-An-lisis-Empresarial-gradio.svg)](https://github.com/efrenbohorquez/Dashboard-de-An-lisis-Empresarial-gradio/stargazers)

## 🎯 Descripción del Proyecto

Dashboard profesional de análisis empresarial desarrollado con **Python**, **Gradio**, **SQLite** y **Machine Learning**. Incluye visualizaciones interactivas, predicciones ML y gestión de datos en tiempo real.

> 🚀 **Demo Live**: [Ver Dashboard en Acción](https://github.com/efrenbohorquez/Dashboard-de-An-lisis-Empresarial-gradio)

### 📸 Screenshots

| Dashboard Principal | Predicciones ML | Gestión de Ventas |
|:---:|:---:|:---:|
| ![Dashboard](docs/images/dashboard.png) | ![ML](docs/images/predictions.png) | ![Sales](docs/images/sales.png) |

### 🚀 Características Principales

- **📊 Dashboard Interactivo**: Métricas en tiempo real con visualizaciones dinámicas
- **🤖 Machine Learning**: Predicciones de ventas usando Random Forest
- **💾 Base de Datos**: SQLite para persistencia de datos
- **📈 Visualizaciones**: Gráficos interactivos con Matplotlib
- **🔧 Arquitectura Profesional**: Logging, configuración, tests y Docker
- **🌐 Interfaz Web**: Dashboard completo accesible via navegador

---

## 🏗️ Arquitectura del Proyecto

```
📁 Dashboard Empresarial/
├── 📄 main.py                    # Aplicación principal orquestadora
├── 📄 dashboard_optimizado.py    # Dashboard funcional optimizado
├── 📄 demo_app.py               # Demo completa (con issues)
├── 📄 simple_demo.py            # Demo simple
├── 📄 requirements.txt          # Dependencias del proyecto
├── 📄 Dockerfile               # Configuración Docker
├── 📄 docker-compose.yml       # Orquestación de contenedores
├── 📄 .gitignore              # Archivos a ignorar en Git
│
├── 📁 backend/                  # Lógica de negocio y API
│   ├── __init__.py
│   ├── app.py                   # Aplicación principal backend
│   ├── api.py                   # Endpoints API con Reflex
│   ├── database.py              # Configuración base de datos
│   ├── models.py                # Modelos de datos (SQLAlchemy + Pydantic)
│   ├── services.py              # Lógica de negocio
│   └── utils.py                 # Utilidades generales
│
├── 📁 frontend/                 # Interfaz de usuario
│   ├── __init__.py
│   ├── app.py                   # Aplicación Gradio principal
│   ├── components.py            # Componentes UI reutilizables
│   └── controllers.py           # Controladores de la UI
│
├── 📁 config/                   # Configuración del sistema
│   ├── __init__.py
│   ├── settings.py              # Configuraciones por ambiente
│   └── logger.py                # Sistema de logging
│
├── 📁 tests/                    # Suite de tests
│   ├── __init__.py
│   ├── conftest.py              # Configuración pytest
│   ├── test_models.py           # Tests de modelos
│   ├── test_services.py         # Tests de servicios
│   ├── test_utils.py            # Tests de utilidades
│   └── test_config.py           # Tests de configuración
│
├── 📁 logs/                     # Archivos de log
├── 📁 data/                     # Archivos de datos
└── 📁 static/                   # Archivos estáticos
```

---

## ⚙️ Tecnologías Utilizadas

### 🐍 Backend
- **Python 3.9+**: Lenguaje principal
- **FastAPI**: Framework web moderno y rápido
- **SQLAlchemy**: ORM para manejo de base de datos
- **SQLite**: Base de datos embebida
- **Pydantic**: Validación de datos y serialización

### 🎨 Frontend
- **Gradio 5.x**: Framework para interfaces web interactivas
- **Matplotlib/Seaborn**: Visualización de datos
- **Plotly**: Gráficos interactivos avanzados

### 🤖 Machine Learning
- **scikit-learn**: Algoritmos de ML (Random Forest)
- **pandas**: Manipulación de datos
- **numpy**: Computación científica

### 🛠️ Herramientas de Desarrollo
- **pytest**: Framework de testing
- **loguru**: Sistema de logging avanzado
- **Docker**: Containerización
- **black/flake8**: Formateo y linting de código

---

## 🚀 Instalación y Configuración

### 📋 Prerequisitos

- Python 3.9 o superior
- pip (gestor de paquetes de Python)
- Git (opcional, para clonar el repositorio)

### 🔧 Instalación Local

1. **Clonar el repositorio** (si aplica):
```bash
git clone <repository-url>
cd dashboard-empresarial
```

2. **Crear entorno virtual**:
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Instalar dependencias**:
```bash
pip install -r requirements.txt
```

4. **Ejecutar la aplicación**:

**Opción A: Dashboard Optimizado (Recomendado)**
```bash
python dashboard_optimizado.py
```

**Opción B: Aplicación Principal (Requiere Reflex)**
```bash
python main.py
```

5. **Acceder al dashboard**:
   - Abrir navegador en: `http://localhost:7860`

### 🐳 Instalación con Docker

1. **Construir imagen Docker**:
```bash
docker-compose build
```

2. **Ejecutar con Docker Compose**:
```bash
docker-compose up -d
```

3. **Acceder al dashboard**:
   - Frontend: `http://localhost:7860`
   - Backend: `http://localhost:8000` (si aplica)

---

## 📖 Guía de Uso

### 🏠 Dashboard Principal

El dashboard principal muestra:

- **💰 Métricas en Tiempo Real**: Total de ventas, productos vendidos, ticket promedio
- **📊 Gráfico de Ventas por Producto**: Visualización horizontal de ventas
- **🗺️ Distribución por Región**: Gráfico de pastel con distribución geográfica
- **🔄 Botones de Actualización**: Para refrescar datos en tiempo real

### 🔮 Predicciones ML

Sección de machine learning que incluye:

- **🤖 Algoritmo Random Forest**: Entrenado con datos históricos
- **📈 Predicciones a 30 días**: Proyección de ventas futuras
- **📊 Visualización Interactiva**: Gráfico de líneas con predicciones

### ➕ Gestión de Ventas

Interfaz para agregar nuevas transacciones:

- **Formulario de Venta**: Producto, cantidad, precio, región
- **✅ Validación de Datos**: Verificación automática de campos
- **💾 Persistencia**: Almacenamiento automático en SQLite

---

## 🧪 Testing

### 🔬 Ejecutar Tests

**Tests unitarios completos**:
```bash
pytest tests/ -v
```

**Tests con cobertura**:
```bash
pytest tests/ --cov=. --cov-report=html
```

**Test rápido del dashboard**:
```bash
python test_dashboard.py
```

### 📊 Cobertura de Tests

Los tests cubren:
- ✅ **Modelos de datos**: Validación SQLAlchemy y Pydantic
- ✅ **Servicios de negocio**: Lógica de aplicación
- ✅ **Utilidades**: Funciones de apoyo
- ✅ **Configuración**: Settings y logging
- ✅ **Dashboard**: Funcionalidad principal

---

## 🔧 Configuración

### 🌍 Variables de Entorno

El proyecto soporta diferentes ambientes via variables de entorno:

```bash
# Configuración básica
PROJECT_NAME="Dashboard Empresarial"
VERSION="1.0.0"
DEBUG=True

# Servidor
HOST="0.0.0.0"
PORT=8000
GRADIO_PORT=7860

# Base de datos
DATABASE_URL="sqlite:///./dashboard.db"

# Logging
LOG_LEVEL="INFO"
LOG_FORMAT="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
```

### ⚙️ Configuraciones por Ambiente

- **Development**: Debug activo, logs detallados
- **Testing**: Base de datos en memoria, mocks
- **Production**: Optimizaciones, logs estructurados

---

## 📁 Estructura de Datos

### 🗃️ Modelo de Base de Datos

**Tabla: sales**
```sql
CREATE TABLE sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha DATE,
    producto TEXT,
    cantidad INTEGER,
    precio DECIMAL(10,2),
    total DECIMAL(10,2),
    region TEXT
);
```

### 📊 Datos de Ejemplo

El sistema genera automáticamente 1000 registros de ejemplo con:
- **4 productos**: Producto A, B, C, D
- **4 regiones**: Norte, Sur, Este, Oeste
- **Fechas aleatorias**: Último año
- **Precios**: Entre $10 y $500
- **Cantidades**: Entre 1 y 100 unidades

---

## 🚀 Deployment

### 🌐 Deployment Local

1. **Configurar entorno de producción**:
```bash
export ENVIRONMENT=Production
export DEBUG=False
export LOG_LEVEL=WARNING
```

2. **Usar gunicorn para producción**:
```bash
gunicorn -w 4 -k uvicorn.workers.UvicornWorker backend.app:app
```

### ☁️ Deployment en la Nube

**Docker Hub**:
```bash
docker build -t dashboard-empresarial .
docker push your-registry/dashboard-empresarial
```

**Variables de entorno recomendadas**:
- `DATABASE_URL`: URL de base de datos externa
- `LOG_LEVEL=INFO`
- `DEBUG=False`

---

## 🔍 Troubleshooting

### ❌ Problemas Comunes

**1. Error de importación de Reflex**
```bash
# Solución: Usar dashboard_optimizado.py en lugar de main.py
python dashboard_optimizado.py
```

**2. Puerto ocupado**
```bash
# Cambiar puerto en configuración o matar proceso
netstat -ano | findstr :7860
taskkill /PID <PID> /F
```

**3. Error de dependencias**
```bash
# Reinstalar dependencias
pip install --upgrade -r requirements.txt
```

**4. Base de datos corrupta**
```bash
# Eliminar y regenerar base de datos
rm demo_dashboard.db
python dashboard_optimizado.py
```

### 📋 Logs de Depuración

Los logs se guardan en:
- `logs/app.log`: Log principal de aplicación
- `logs/errors.log`: Solo errores críticos
- `logs/access.log`: Accesos web (si aplica)

---

## 🤝 Contribución

### 🔧 Desarrollo

1. **Fork del repositorio**
2. **Crear rama de feature**: `git checkout -b feature/nueva-funcionalidad`
3. **Commit cambios**: `git commit -m 'Agregar nueva funcionalidad'`
4. **Push a la rama**: `git push origin feature/nueva-funcionalidad`
5. **Abrir Pull Request**

### 📝 Estándares de Código

- **Formateo**: `black .`
- **Linting**: `flake8 .`
- **Tipos**: `mypy .`
- **Tests**: `pytest tests/`

---

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver archivo `LICENSE` para más detalles.

---

## 👥 Autores

- **GitHub Copilot** - Desarrollo principal
- **Usuario** - Requisitos y especificaciones

---

## 🙏 Agradecimientos

- **Gradio Team** - Framework de interfaz web
- **FastAPI** - Framework web moderno
- **scikit-learn** - Herramientas de ML
- **SQLAlchemy** - ORM robusto

---

## 📞 Soporte

Para soporte técnico o preguntas:

1. **Revisar documentación** en este README
2. **Consultar logs** en directorio `logs/`
3. **Ejecutar tests** para identificar problemas
4. **Abrir issue** en el repositorio (si aplica)

---

*Última actualización: Octubre 2025*