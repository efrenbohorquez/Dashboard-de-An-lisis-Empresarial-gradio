# Usa imagen base de Python 3.9
FROM python:3.9-slim

# Establece variables de entorno
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Crea directorio de trabajo
WORKDIR /app

# Instala dependencias del sistema
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copia requirements y instala dependencias Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia el código de la aplicación
COPY . .

# Crea directorios necesarios
RUN mkdir -p logs data

# Expone puertos
EXPOSE 8000 7860

# Define volúmenes para persistencia
VOLUME ["/app/logs", "/app/data"]

# Comando por defecto
CMD ["python", "main.py"]