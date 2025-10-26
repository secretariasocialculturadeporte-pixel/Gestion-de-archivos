# docflow_backend/config/celery.py

import os
from celery import Celery
from django.conf import settings

# --- Configuración Base ---

# Establece el módulo de configuración de Django que Celery debe usar.
# La variable 'DJANGO_SETTINGS_MODULE' le dice a Celery (y a Django) dónde
# encontrar el archivo settings.py.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Crea la instancia de la aplicación Celery.
# El primer argumento es el nombre del módulo actual, para que Celery
# pueda autodescubrir tareas.
app = Celery('config')

# --- Configuración desde Django settings.py ---

# Celery se configurará usando las variables definidas en el archivo settings.py.
# El 'namespace="CELERY"' significa que todas las claves de configuración de Celery
# en settings.py deben empezar con el prefijo "CELERY_", por ejemplo, CELERY_BROKER_URL.
# Esto mantiene la configuración de Celery ordenada y separada de otras configuraciones.
app.config_from_object('django.conf:settings', namespace='CELERY')


# --- Autodescubrimiento de Tareas ---

# Celery buscará automáticamente en todas las 'INSTALLED_APPS' de tu proyecto
# un archivo llamado 'tasks.py' y registrará cualquier tarea que encuentre allí.
# Esto es lo que hace que @shared_task funcione de manera tan limpia.
# No necesitas importar manualmente cada tarea aquí.
app.autodiscover_tasks()

# --- Tarea de Depuración (Opcional pero útil) ---

# Es una buena práctica tener una tarea simple para probar que el worker de Celery
# está funcionando correctamente y conectado a Redis.
# Puedes ejecutarla desde una shell de Django: from config.celery import debug_task; debug_task.delay()
@app.task(bind=True)
def debug_task(self):
    """Una tarea de ejemplo para propósitos de depuración."""
    print(f'Request: {self.request!r}')
    return "Celery worker is running correctly."
