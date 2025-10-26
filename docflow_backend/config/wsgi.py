# docflow_backend/config/wsgi.py

"""
WSGI config for el proyecto DocFlow.

Expone el 'callable' de la aplicación WSGI como una variable a nivel de módulo llamada ``application``.

Para más información sobre esto, visita:
https://docs.djangoproject.com/en/stable/howto/deployment/wsgi/
"""

import os

from django.core.wsgi import get_wsgi_application

# De forma similar a asgi.py, esta línea asegura que Django sepa dónde
# encontrar el archivo de settings, que es crucial para la ejecución.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# get_wsgi_application() carga todos los modelos y configuraciones de Django
# y devuelve una aplicación WSGI que los servidores como Gunicorn pueden usar
# para pasarle las peticiones HTTP.
application = get_wsgi_application()

# En la mayoría de los casos, este archivo no necesita más modificaciones.
# Es el puente estándar y altamente optimizado entre el mundo del servidor web
# y el framework Django.
