# docflow_backend/Dockerfile

# --- ETAPA 1: Builder ---
# Usamos una imagen de Python completa que contiene las herramientas de compilación
# necesarias para instalar algunas dependencias de Python (ej. psycopg2).
FROM python:3.11-slim as builder

# Configuraciones de entorno para la construcción
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Instalamos dependencias a nivel de sistema operativo
# build-essential y libpq-dev son necesarias para compilar librerías como psycopg2
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential libpq-dev

# Establecemos el directorio de trabajo
WORKDIR /app

# Creamos un entorno virtual dentro de la etapa de construcción
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copiamos e instalamos las dependencias. Esto se cachea eficientemente.
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt


# --- ETAPA 2: Runner ---
# Esta es la imagen final. Usamos una imagen "slim" para que sea más pequeña y segura.
FROM python:3.11-slim

# Configuraciones de entorno para la ejecución en producción
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Creamos un grupo y un usuario no-root para correr la aplicación
RUN addgroup --system appgroup && adduser --system --group appuser

# Creamos el directorio de la aplicación y asignamos permisos
WORKDIR /app
RUN mkdir -p /app/staticfiles && \
    chown -R appuser:appgroup /app

# Copiamos el entorno virtual con las dependencias ya instaladas desde la etapa 'builder'
COPY --from=builder /opt/venv /opt/venv

# Activamos el entorno virtual
ENV PATH="/opt/venv/bin:$PATH"

# Copiamos el código fuente de la aplicación
COPY . .

# Recolectamos los archivos estáticos (para el admin de Django)
RUN python manage.py collectstatic --noinput

# Cambiamos al usuario no-root
USER appuser

# Exponemos el puerto en el que correrá Gunicorn
EXPOSE 8000

# El comando final para iniciar la aplicación en producción.
# El número de workers se puede configurar con una variable de entorno.
# Se recomienda (2 * num_cores) + 1.
# El --log-file - se asegura que los logs se impriman a stdout/stderr para que Docker los recoja.
CMD ["gunicorn", \
    "--bind", "0.0.0.0:8000", \
    "--workers", "3", \
    "--log-level", "info", \
    "--log-file", "-", \
    "config.wsgi:application" \
]
