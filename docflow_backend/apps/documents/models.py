# docflow_backend/apps/documents/models.py

import uuid
from django.db import models
from django.conf import settings
from apps.companies.models import Company

# ==============================================================================
# MODELOS DE CATÁLOGO (Configuración por Compañía)
# ==============================================================================

class ProcessType(models.Model):
    """
    Representa las categorías de procesos de alto nivel (TP).
    Ej: Estratégicos (ES), Misionales (MI), Apoyo (AP).
    Cada compañía define sus propias categorías.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='process_types')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=4)

    class Meta:
        unique_together = ('company', 'code') # El código es único DENTRO de cada compañía
        ordering = ['name']
        verbose_name = "Process Type"

    def __str__(self): return f"{self.name} ({self.company.code})"

class Process(models.Model):
    """
    Representa un proceso específico de negocio (PPP).
    Ej: Gestión de Calidad (CAL), Gestión de Contratación (CTR).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='processes')
    process_type = models.ForeignKey(ProcessType, on_delete=models.CASCADE, related_name='processes')
    name = models.CharField(max_length=150)
    code = models.CharField(max_length=10)

    class Meta:
        unique_together = ('company', 'code') # El código del proceso es único en la compañía
        ordering = ['name']
        verbose_name = "Process"

    def __str__(self): return self.name

class DocumentType(models.Model):
    """
    Representa el tipo de documento (DD).
    Ej: Manual (MA), Formato (FO), Procedimiento (PR).
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='document_types')
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=4)

    class Meta:
        unique_together = ('company', 'code')
        ordering = ['name']
        verbose_name = "Document Type"

    def __str__(self): return f"{self.name} ({self.company.code})"

# ==============================================================================
# MODELOS DE DOCUMENTO (Estructura de Versionado)
# ==============================================================================

class Document(models.Model):
    """
    Representa el "concepto" o "contenedor" abstracto de un documento.
    La codificación se define aquí, ya que es la misma para todas sus versiones.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='documents')
    process = models.ForeignKey(Process, on_delete=models.PROTECT, related_name='documents')
    document_type = models.ForeignKey(DocumentType, on_delete=models.PROTECT, related_name='documents')

    # Codificación autogenerada
    document_code = models.CharField(max_length=100, blank=True, db_index=True)
    sequence = models.PositiveIntegerField()

    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='created_documents')
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        unique_together = ('company', 'document_code')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'process']),
            models.Index(fields=['company', 'document_type']),
        ]

    def __str__(self):
        return self.document_code

class DocumentVersion(models.Model):
    """
    Representa una versión específica y tangible de un documento en un punto del tiempo.
    Cada versión tiene su propio archivo, título y metadatos.
    """
    id = models.AutoField(primary_key=True) # Un int simple es suficiente aquí.
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='versions')
    version_number = models.PositiveIntegerField(default=1)

    title = models.CharField(max_length=255)
    validity_year = models.PositiveIntegerField()

    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='uploaded_versions')
    uploaded_at = models.DateTimeField(auto_now_add=True, db_index=True)

    # Campos del archivo, se llenan de forma asíncrona
    original_filename = models.CharField(max_length=255, blank=True)
    external_file_id = models.CharField(max_length=255, blank=True, help_text="Clave/ID del archivo cifrado en la nube")
    file_hash_sha256 = models.CharField(max_length=64, blank=True)

    # (Futuro) Datos de IA
    extracted_data = models.JSONField(null=True, blank=True)

    class Meta:
        unique_together = ('document', 'version_number')
        ordering = ['-version_number']
        get_latest_by = 'version_number'

    def __str__(self):
        return f"{self.document.document_code} (v{self.version_number})"

# ==============================================================================
# MODELO PARA REGLAS DE NEGOCIO
# ==============================================================================
class BusinessRule(models.Model):
    """
    Modelo para la automatización gobernada por el usuario (Workflows).
    """
    class ActionType(models.TextChoices):
        SEND_EMAIL = 'SEND_EMAIL', 'Enviar Email de Notificación'
        SEND_SLACK = 'SEND_SLACK', 'Notificar a Canal de Slack'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='rules')
    name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)

    # Trigger (Disparador)
    trigger_process = models.ForeignKey(Process, on_delete=models.CASCADE)
    trigger_document_type = models.ForeignKey(DocumentType, on_delete=models.CASCADE)

    # Action (Acción)
    action_type = models.CharField(max_length=20, choices=ActionType.choices)
    action_payload = models.JSONField(
        help_text="Ejemplo para Email: {'to_emails': ['a@b.com'], 'subject': '...'} "
                  "Ejemplo para Slack: {'webhook_url': '...', 'channel': '#general'}"
    )

    class Meta:
        ordering = ['name']
        verbose_name = "Business Rule"

    def __str__(self):
        return self.name
