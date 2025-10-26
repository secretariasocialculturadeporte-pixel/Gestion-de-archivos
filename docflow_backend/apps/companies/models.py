# docflow_backend/apps/companies/models.py
from django.db import models
import uuid

class Company(models.Model):
    """
    Representa una empresa cliente (inquilino) en el sistema.
    Cada compañía opera en un silo de datos separado.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(
        max_length=200,
        unique=True,
        help_text="Nombre legal y completo de la empresa cliente."
    )
    code = models.CharField(
        max_length=10,
        unique=True,
        help_text="Código corto y único usado en la codificación de documentos (ej. SNT, TRVW)."
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Indica si la suscripción de la compañía está activa. Desmarcar para suspender el acceso."
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Company"
        verbose_name_plural = "Companies"
        ordering = ['name']

    def __str__(self):
        return self.name
