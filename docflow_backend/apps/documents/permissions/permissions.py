# docflow_backend/apps/documents/permissions/permissions.py
from rest_framework.permissions import BasePermission, SAFE_METHODS
from apps.users.models import CustomUser

class IsInSameCompany(BasePermission):
    """
    Permiso para asegurar que el objeto solicitado pertenezca a la misma
    compañía que el usuario que realiza la petición.

    Este es el permiso fundamental para la seguridad multi-inquilino (multi-tenant).
    Evita que un usuario de la Compañía A pueda siquiera ver los datos de la Compañía B,
    incluso si adivina la URL o el ID del objeto.
    """

    message = "You do not have permission to access objects of this company."

    def has_object_permission(self, request, view, obj):
        # El objeto `obj` debe tener un atributo `company`.
        # La mayoría de nuestros modelos lo tienen (Document, Process, DocumentType).
        if hasattr(obj, 'company'):
            return obj.company == request.user.company

        # Para objetos anidados, como DocumentVersion, que no tienen una FK directa
        # a `company` pero sí a `document` (que sí la tiene).
        if hasattr(obj, 'document'):
            return obj.document.company == request.user.company

        # Si el objeto no tiene información de compañía, lo denegamos por seguridad.
        return False


class IsAdminOrEditor(BasePermission):
    """
    Permite el acceso solo a usuarios con rol de Administrador o Editor
    dentro de su compañía. Este permiso es para acciones de escritura.
    """
    message = "You must be an Admin or Editor to perform this action."

    def has_permission(self, request, view):
        # Usamos `has_permission` porque esta es una comprobación a nivel de rol,
        # no a nivel de objeto. Se aplica a acciones como CREATE.
        if not request.user.is_authenticated:
            return False
        return request.user.role in [CustomUser.Role.ADMIN, CustomUser.Role.EDITOR]


class CanReadAndIsSameCompany(BasePermission):
    """
    Un permiso compuesto y completo que aplica nuestra lógica de negocio principal:

    1. CUALQUIER usuario autenticado puede realizar acciones de solo lectura
       (GET, HEAD, OPTIONS).

    2. SOLO los Editores o Administradores pueden realizar acciones de escritura
       (POST, PUT, PATCH, DELETE).

    3. ADEMÁS, para cualquier acción de detalle sobre un objeto específico,
       el objeto DEBE pertenecer a la misma compañía que el usuario.
    """
    message = "Access denied."

    def has_permission(self, request, view):
        # Si la petición es de solo lectura (GET, etc.), todos los autenticados
        # tienen permiso para acceder a la vista.
        if request.method in SAFE_METHODS:
            return request.user.is_authenticated

        # Si la petición es de escritura, solo los Admins o Editores pueden pasar.
        # Aquí reutilizamos la lógica de IsAdminOrEditor.
        return IsAdminOrEditor().has_permission(request, view)

    def has_object_permission(self, request, view, obj):
        # Para CUALQUIER acción sobre un objeto (lectura o escritura),
        # SIEMPRE verificamos que el objeto pertenezca a la compañía correcta.
        # Reutilizamos la lógica de IsInSameCompany.
        return IsInSameCompany().has_object_permission(request, view, obj)
