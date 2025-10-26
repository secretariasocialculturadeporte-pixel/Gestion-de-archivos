# docflow_backend/apps/companies/apps.py

from django.apps import AppConfig

class CompaniesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.companies' # Ruta completa a la aplicación
    verbose_name = "Companies" # Nombre legible para el admin de Django
