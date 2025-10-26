# docflow_backend/apps/audit/services.py
from .models import AuditLog

def get_ip_from_request(request):
    """Helper para obtener la IP del cliente de forma segura."""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


class AuditLogger:
    """
    Clase de servicio para centralizar la creación de entradas de log.
    Esta es la única forma en que se deben crear nuevos logs de auditoría.
    """
    @staticmethod
    def log(user, action: AuditLog.Action, request=None, details: dict = None, company=None):
        """
        Crea una nueva entrada en el log de auditoría.

        Args:
            user: El objeto CustomUser que realiza la acción (puede ser None para acciones del sistema).
            action: Una de las opciones de AuditLog.Action.
            request: El objeto de petición de Django/DRF (opcional, para obtener la IP).
            details: Un diccionario con información contextual sobre el evento.
            company: El objeto Company afectado (opcional, se puede inferir del usuario).
        """

        # Infiere la compañía del usuario si no se proporciona explícitamente.
        log_company = company
        if user and not log_company:
            log_company = user.company

        AuditLog.objects.create(
            user_id=str(user.id) if user else None,
            username=user.username if user else "System",
            company=log_company,
            action=action,
            ip_address=get_ip_from_request(request) if request else None,
            details=details or {}
        )
