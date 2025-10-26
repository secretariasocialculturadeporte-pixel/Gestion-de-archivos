#!/usr/bin/env python
# docflow_backend/manage.py
"""
Django's command-line utility for administrative tasks.

Este script es el principal punto de entrada para ejecutar comandos de gestión
relacionados con tu proyecto Django. Funciona como un "wrapper" delgado
alrededor de django.core.management.

Algunos ejemplos de uso desde la terminal:
- `python manage.py runserver`: Inicia el servidor de desarrollo.
- `python manage.py makemigrations`: Crea nuevos archivos de migración basados en los
  cambios de tus modelos.
- `python manage.py migrate`: Aplica las migraciones a la base de datos.
- `python manage.py shell`: Abre una shell interactiva de Python con tu
  proyecto ya cargado.
- `python manage.py createsuperuser`: Crea un usuario administrador.

Para una lista completa de comandos, ejecuta:
- `python manage.py help`
"""
import os
import sys
from dotenv import load_dotenv

def main():
    """Run administrative tasks."""

    # Cargamos las variables de entorno del archivo .env al inicio.
    # Esto es útil para que comandos como 'runserver' o 'shell'
    # tengan acceso a las variables definidas en .env.
    load_dotenv()

    # Asegura que el módulo de configuración del proyecto esté disponible
    # en el path de Python. Django lo necesita para saber qué settings usar.
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

    # Delega la ejecución del comando al core de Django.
    # sys.argv contiene los argumentos pasados por la línea de comandos.
    # ej: ['manage.py', 'runserver', '8080']
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
