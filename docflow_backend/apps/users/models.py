# docflow_backend/apps/users/models.py
import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from apps.companies.models import Company

class CustomUser(AbstractUser):
    """
    Modelo de usuario personalizado que extiende el usuario base de Django.
    Se añade un rol y una vinculación obligatoria a una compañía.
    """
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Administrador'
        EDITOR = 'EDITOR', 'Editor'
        VIEWER = 'VIEWER', 'Lector'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='users',
        null=True, # null=True es para que el createsuperuser funcione sin compañía
        blank=True
    )
    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.VIEWER
    )

    def __str__(self):
        return self.username
