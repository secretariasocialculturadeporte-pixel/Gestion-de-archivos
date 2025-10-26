# docflow_backend/config/urls.py

from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView # Para la documentación de la API

urlpatterns = [
    # --- Rutas Administrativas y de Depuración ---
    path('admin/', admin.site.urls),

    # --- Rutas de API Principales ---
    # Se recomienda prefijar todas las URLs de la API con 'api/v1/' para versionado
    path('api/v1/', include([
        # Endpoints de Autenticación de Usuario y JWT
        path('auth/', include('apps.users.urls')),
        path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
        path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

        # Endpoints de la Aplicación de Documentos
        path('', include('apps.documents.urls')),

        # (Aquí se añadirían las URLs de otras aplicaciones en el futuro)
    ])),

    # --- Rutas para la Documentación Automática de la API (drf-spectacular) ---
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    # La UI de Swagger para la documentación interactiva
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),

    # --- Rutas de Monitorización (Prometheus) ---
    path('prometheus/', include('django_prometheus.urls')),
]
