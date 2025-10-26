# docflow_backend/apps/audit/models.py
from django.db import models
from django.conf import settings
from apps.companies.models import Company

class AuditLog(models.Model):
    """
    Registra eventos de auditoría críticos en el sistema.
    Este registro es inmutable por diseño; solo se crean nuevas entradas.
    """
    class Action(models.TextChoices):
        # Acciones de Usuario
        USER_LOGIN_SUCCESS = 'USER_LOGIN_SUCCESS', 'Inicio de sesión exitoso'
        USER_LOGIN_FAILED = 'USER_LOGIN_FAILED', 'Intento de inicio de sesión fallido'
        USER_REGISTERED = 'USER_REGISTERED', 'Usuario registrado'

        # Acciones de Documento
        DOCUMENT_CREATED = 'DOCUMENT_CREATED', 'Creó concepto de documento'
        VERSION_UPLOADED = 'VERSION_UPLOADED', 'Subió nueva versión de documento'
        VERSION_DOWNLOADED = 'VERSION_DOWNLOADED', 'Descargó versión de documento'
        VERSION_DELETED = 'VERSION_DELETED', 'Eliminó versión de documento'

        # Acciones de Permisos/Admin
        USER_PERMISSIONS_CHANGED = 'USER_PERMISSIONS_CHANGED', 'Cambió permisos de usuario'
        COMPANY_SETTINGS_UPDATED = 'COMPANY_SETTINGS_UPDATED', 'Actualizó configuración de la compañía'

    # Usamos CharField en lugar de ForeignKey para evitar la eliminación en cascada.
    # Si un usuario es borrado, sus acciones pasadas deben permanecer registradas.
    user_id = models.CharField(max_length=255, null=True, blank=True)
    username = models.CharField(max_length=150, null=True, blank=True)

    company = models.ForeignKey(
        Company,
        on_delete=models.SET_NULL, # Si la compañía se borra, el log no se borra.
        null=True,
        blank=True
    )

    action = models.CharField(
        max_length=50,
        choices=Action.choices,
        help_text="La acción específica que fue realizada."
    )

    timestamp = models.DateTimeField(
        auto_now_add=True,
        db_index=True
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="Dirección IP de origen de la petición."
    )

    details = models.JSONField(
        default=dict,
        help_text="Un objeto JSON con detalles contextuales del evento."
    )

    # Ejemplo de 'details' para VERSION_DOWNLOADED:
    # {
    #   "document_id": "uuid-del-documento",
    #   "document_code": "OP-RES-IT-01",
    #   "version_id": 123,
    #   "version_number": 2,
    # }

    class Meta:
        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"
        ordering = ['-timestamp']
