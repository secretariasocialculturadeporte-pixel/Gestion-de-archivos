# docflow_backend/apps/documents/admin.py

from django.contrib import admin
from .models import ProcessType, Process, DocumentType, Document, DocumentVersion, BusinessRule

class DocumentVersionInline(admin.TabularInline):
    """
    Permite ver y añadir nuevas versiones directamente desde la página
    del Documento "contenedor", lo cual es muy intuitivo.
    """
    model = DocumentVersion
    # No permite añadir nuevas versiones en línea para mantener un flujo limpio
    # Las nuevas versiones deberían seguir el proceso de subida normal
    has_add_permission = lambda self, request, obj=None: False

    fields = ('version_number', 'title', 'validity_year', 'uploaded_by', 'uploaded_at', 'external_file_id')
    readonly_fields = ('version_number', 'uploaded_by', 'uploaded_at', 'external_file_id')
    extra = 0 # No muestra formularios extra para añadir

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    """Panel de administración para el Documento "contenedor"."""
    list_display = (
        'document_code',
        'get_latest_version_title',
        'company',
        'process',
        'created_at',
    )
    list_filter = ('company', 'process__process_type')
    search_fields = ('document_code', 'versions__title') # Buscar por título en sus versiones
    inlines = [DocumentVersionInline]

    readonly_fields = ('document_code', 'company', 'process', 'document_type', 'sequence', 'created_by', 'created_at')

    @admin.display(description="Latest Title", ordering='versions__title')
    def get_latest_version_title(self, obj):
        # Eficiente si 'versions' está pre-cargado
        latest_version = obj.versions.order_by('-version_number').first()
        return latest_version.title if latest_version else "N/A"

# Registros simples para los modelos de catálogo
@admin.register(ProcessType)
class ProcessTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'company')
    list_filter = ('company',)
    search_fields = ('name', 'code')

@admin.register(Process)
class ProcessAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'process_type', 'company')
    list_filter = ('company', 'process_type')
    search_fields = ('name', 'code')

@admin.register(DocumentType)
class DocumentTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'company')
    list_filter = ('company',)
    search_fields = ('name', 'code')

@admin.register(BusinessRule)
class BusinessRuleAdmin(admin.ModelAdmin):
    list_display = ('name', 'company', 'trigger_process', 'trigger_document_type', 'action_type')
    list_filter = ('company', 'action_type')
