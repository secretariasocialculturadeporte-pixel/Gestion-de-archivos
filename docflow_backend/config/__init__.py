# docflow_backend/config/__init__.py

# Este truco asegura que la aplicación Celery (@shared_task) sea descubierta y
# cargada en memoria en cuanto Django arranca. Sin esto, las llamadas a tareas
# asíncronas desde tus vistas fallarían.

from .celery import app as celery_app

# __all__ es una convención que define la API pública de este paquete.
# En este caso, hacemos que 'celery_app' esté disponible para otras partes
# del proyecto si necesitaran importarla directamente.
__all__ = ('celery_app',)
