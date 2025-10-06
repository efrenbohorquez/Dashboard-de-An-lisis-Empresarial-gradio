# Dashboard de Análisis Empresarial

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Gradio](https://img.shields.io/badge/Gradio-UI-orange)
![Reflex](https://img.shields.io/badge/Reflex-Backend-green)

## Descripción

Dashboard empresarial completo que combina **Gradio** para la interfaz de usuario y **Reflex** para el backend. Incluye análisis de ventas, gestión de usuarios y predicciones con ML.

## Características

- 🚀 **Backend optimizado** con Reflex
- 🎨 **Interfaz moderna** con Gradio
- 📊 **Análisis de datos** en tiempo real
- 🤖 **Predicciones ML** con scikit-learn
- 🔐 **Autenticación** de usuarios
- 📝 **Logging** estructurado
- ✅ **Tests** comprehensivos
- 🐳 **Docker** ready

## Instalación

### Prerrequisitos

- Python 3.9+
- pip o poetry

### Instalación rápida

```bash
# Clonar repositorio
git clone <url-repo>
cd dashcboard-gradio

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar aplicación
python main.py
```

### Con Docker

```bash
docker build -t dashboard-app .
docker run -p 7860:7860 -p 3000:3000 dashboard-app
```

## Uso

1. **Iniciar backend**: `python backend/main.py`
2. **Iniciar frontend**: `python frontend/app.py`
3. Abrir navegador en `http://localhost:7860`

## Estructura del Proyecto

```
dashcboard GRADIO/
├── backend/           # Backend con Reflex
├── frontend/          # Frontend con Gradio
├── config/            # Configuraciones
├── tests/             # Tests unitarios e integración
├── docs/              # Documentación
├── logs/              # Archivos de log
├── requirements.txt   # Dependencias
├── docker-compose.yml # Docker compose
└── README.md          # Este archivo
```

## Contribuir

1. Fork el proyecto
2. Crea una rama (`git checkout -b feature/nueva-caracteristica`)
3. Commit cambios (`git commit -am 'Agregar nueva característica'`)
4. Push a la rama (`git push origin feature/nueva-caracteristica`)
5. Abre un Pull Request

## Licencia

MIT License - ver archivo [LICENSE](LICENSE) para detalles.