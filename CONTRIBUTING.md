# Contributing to Dashboard de Análisis Empresarial

¡Gracias por tu interés en contribuir a este proyecto! 🎉

## 🚀 Cómo Contribuir

### 🐛 Reportar Bugs

1. **Busca issues existentes** para evitar duplicados
2. **Usa el template de bug report** al crear un nuevo issue
3. **Incluye información detallada**:
   - Versión de Python
   - Sistema operativo
   - Pasos para reproducir
   - Comportamiento esperado vs actual
   - Screenshots si es relevante

### 💡 Sugerir Nuevas Características

1. **Revisa las características planificadas** en los issues
2. **Usa el template de feature request**
3. **Describe claramente**:
   - El problema que resuelve
   - La solución propuesta
   - Alternativas consideradas
   - Impacto en usuarios existentes

### 🔧 Contribuir Código

#### Configuración del Entorno de Desarrollo

```bash
# 1. Fork el repositorio en GitHub
# 2. Clona tu fork
git clone https://github.com/tu-usuario/Dashboard-de-Analisis-Empresarial-gradio.git
cd Dashboard-de-Analisis-Empresarial-gradio

# 3. Crea entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# o
venv\Scripts\activate     # Windows

# 4. Instala dependencias de desarrollo
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Si existe

# 5. Instala pre-commit hooks
pre-commit install
```

#### Flujo de Trabajo

1. **Crea una rama** para tu feature/bugfix:
   ```bash
   git checkout -b feature/nueva-caracteristica
   # o
   git checkout -b bugfix/corregir-bug
   ```

2. **Haz tus cambios** siguiendo las guías de estilo

3. **Ejecuta tests**:
   ```bash
   pytest tests/ -v
   python test_dashboard.py
   ```

4. **Verifica calidad del código**:
   ```bash
   black .
   flake8 .
   mypy .
   ```

5. **Commit tus cambios**:
   ```bash
   git add .
   git commit -m "feat: agregar nueva característica X"
   ```

6. **Push y crea Pull Request**:
   ```bash
   git push origin feature/nueva-caracteristica
   ```

#### Convenciones de Commits

Usamos [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` nueva característica
- `fix:` corrección de bug
- `docs:` cambios en documentación
- `style:` formateo, punto y coma faltante, etc.
- `refactor:` refactoring de código
- `test:` agregar o modificar tests
- `chore:` tareas de mantenimiento

### 📝 Guías de Estilo

#### Python

- **PEP 8** compliance usando `black` y `flake8`
- **Type hints** en funciones públicas
- **Docstrings** en formato Google style
- **Tests** para nueva funcionalidad

#### Documentación

- **Markdown** para archivos de documentación
- **Español** para README y documentación de usuario
- **Inglés** para comentarios en código y documentación técnica
- **Emojis** para hacer más visual la documentación

## 🧪 Testing

### Ejecutar Tests

```bash
# Tests completos
pytest tests/ -v --cov=.

# Test específico
pytest tests/test_models.py -v

# Test del dashboard
python test_dashboard.py
```

### Escribir Tests

- **Usa pytest** para todos los tests
- **Fixtures** para configuración común
- **Mocks** para dependencias externas
- **Cobertura** mínima del 80%

## 📚 Documentación

### Actualizar Documentación

- **README.md**: Información general y quick start
- **README_COMPLETO.md**: Documentación técnica detallada
- **docs/**: Documentación adicional y guías
- **Docstrings**: Documentación inline del código

## 🎯 Prioridades del Proyecto

### High Priority
- 🐛 Bug fixes críticos
- 🔒 Mejoras de seguridad
- 📊 Nuevas visualizaciones
- 🚀 Optimizaciones de performance

### Medium Priority
- 🎨 Mejoras de UI/UX
- 📱 Responsividad
- 🔧 Nuevas utilidades
- 📈 Más algoritmos ML

### Low Priority
- 🎭 Themes y personalización
- 🌍 Internacionalización
- 📦 Integraciones adicionales

## 🏆 Reconocimiento

Los contribuidores serán reconocidos en:

- **README.md** en la sección de colaboradores
- **CHANGELOG.md** con sus contribuciones
- **Issues/PRs** con agradecimientos
- **Releases** mencionando las mejoras

## 📞 Contacto

- 📧 **Email**: [efren@ejemplo.com](mailto:efren@ejemplo.com)
- 💬 **Discussions**: Usa GitHub Discussions para preguntas
- 🐛 **Issues**: Para bugs y feature requests
- 📱 **Social**: [@efrenbohorquez](https://github.com/efrenbohorquez)

## 📋 Pull Request Checklist

Antes de enviar tu PR, asegúrate de:

- [ ] **Tests** pasan en tu entorno local
- [ ] **Documentación** actualizada si es necesario
- [ ] **Changelog** actualizado para cambios significativos
- [ ] **Commits** siguen convenciones establecidas
- [ ] **Código** sigue las guías de estilo
- [ ] **Issue** relacionado está vinculado al PR
- [ ] **Screenshots** incluidos si hay cambios visuales

¡Gracias por contribuir! 🙌