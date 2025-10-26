# docflow_backend/apps/companies/admin.py
from django.contrib import admin
from .models import Company

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    """
    Configuración del panel de administración de Django para el modelo Company.
    Permite a los superadministradores gestionar las compañías clientes.
    """
    list_display = ('name', 'code', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'code')

    # Campos que se muestran en el formulario de edición
    fields = ('name', 'code', 'is_active')

    # Los IDs y las fechas se establecen automáticamente
    readonly_fields = ('id', 'created_at', 'updated_at')
