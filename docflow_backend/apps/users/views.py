# docflow_backend/apps/users/views.py

from rest_framework import generics, permissions
from rest_framework.response import Response

from .models import CustomUser
from .serializers.user_serializer import UserSerializer, RegisterSerializer
from apps.audit.services import AuditLogger
from apps.audit.models import AuditLog

class RegisterView(generics.CreateAPIView):
    """
    Endpoint público para el registro de nuevos usuarios.
    En un entorno SaaS real, esto estaría más protegido
    (ej: solo por invitación o por administradores de compañía).
    """
    queryset = CustomUser.objects.all()
    permission_classes = [permissions.AllowAny] # Cualquiera puede registrarse
    serializer_class = RegisterSerializer

    def perform_create(self, serializer):
        user = serializer.save()
        # En este flujo simple, no se asigna compañía al registrarse.
        # Un admin lo haría posteriormente.
        AuditLogger.log(
            user=user,
            action=AuditLog.Action.USER_REGISTERED,
            # request no está disponible en perform_create, se podría pasar de otro modo si es necesario.
            request=self.request,
            details={'username': user.username}
        )

class CurrentUserView(generics.RetrieveAPIView):
    """
    Endpoint para que un usuario autenticado obtenga sus propios datos.
    Es el endpoint ideal para que el frontend se inicialice tras el login.
    URL: /api/auth/me/
    """
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserSerializer

    def get_object(self):
        # Devuelve directamente el usuario de la petición actual,
        # asegurando que nadie pueda ver los datos de otro usuario.
        return self.request.user
