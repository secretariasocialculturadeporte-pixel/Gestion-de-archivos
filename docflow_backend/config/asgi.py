# docflow_backend/config/asgi.py

"""
ASGI config for el proyecto DocFlow.

Expone el 'callable' de la aplicación ASGI como una variable a nivel de módulo llamada ``application``.

Para más información sobre esto, visita:
https://docs.djangoproject.com/en/stable/howto/deployment/asgi/
"""

import os
import django
from django.core.asgi import get_asgi_application

# Establece la variable de entorno para que Django sepa dónde encontrar la configuración.
# Esto es crucial para que la aplicación funcione correctamente en un entorno de producción.
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

# Esta línea carga la configuración de Django. A partir de este punto,
# la aplicación está inicializada.
django.setup()

# get_asgi_application() es la función de Django que proporciona
# la aplicación ASGI principal. Esta manejará las peticiones HTTP y,
# en el futuro, otras conexiones como WebSockets si se configuran.
application = get_asgi_application()

# Si en el futuro se añadieran WebSockets (por ejemplo, con Django Channels),
# este archivo se modificaría para envolver 'application' con un
# router de protocolos, algo como:
#
# from channels.routing import ProtocolTypeRouter, URLRouter
# from channels.auth import AuthMiddlewareStack
# import my_app.routing
#
# application = ProtocolTypeRouter({
#   "http": get_asgi_application(),
#   "websocket": AuthMiddlewareStack(
#       URLRouter(
#           my_app.routing.websocket_urlpatterns
#       )
#   ),
# })
