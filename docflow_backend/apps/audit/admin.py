# docflow_backend/apps/audit/admin.py
from django.contrib import admin
from .models import AuditLog

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """
    Panel de administración para ver el log de auditoría.
    Es estrictamente de SOLO LECTURA para prevenir cualquier manipulación.
    """
    list_display = ('timestamp', 'username', 'get_company_name', 'action', 'ip_address')
    list_filter = ('action', 'company__name', 'timestamp')
    search_fields = ('username', 'details')

    # Hacemos todos los campos de solo lectura en el admin
    readonly_fields = [f.name for f in AuditLog._meta.get_fields()]

    # Sobrescribimos métodos para prevenir la adición o eliminación desde el admin
    def has_add_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description='Company')
    def get_company_name(self, obj):
        # Permite mostrar el nombre de la compañía de forma segura aunque el objeto se haya borrado.
        return obj.company.name if obj.company else "N/A"
