# docflow_backend/apps/users/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import CustomUser

@admin.register(CustomUser)
class UserAdmin(BaseUserAdmin):
    """
    Extiende y personaliza el panel de administración de Django para nuestro CustomUser.
    Permite a los superadministradores asignar compañías y roles.
    """

    # Muestra los nuevos campos en la vista de lista
    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'is_staff',
        'company', # Campo añadido
        'role',    # Campo añadido
    )

    # Añade filtros por compañía y rol
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups', 'company', 'role')

    # Añade los campos personalizados a los fieldsets del formulario
    # Mantenemos los fieldsets del UserAdmin base y añadimos los nuestros.
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Company & Role', {
            'fields': ('company', 'role'),
        }),
    )

    # Añade los campos personalizados a la pantalla de creación de usuario
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Company & Role', {
            'fields': ('company', 'role'),
        }),
    )
