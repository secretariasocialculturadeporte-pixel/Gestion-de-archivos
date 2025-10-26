# docflow_backend/apps/documents/apps.py

from django.apps import AppConfig

class DocumentsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.documents'
    verbose_name = "Document Management"

    # def ready(self):
    #     # Opcional: Importar y conectar señales (signals)
    #     # Ejemplo:
    #     # from . import signals
    #     # pass
