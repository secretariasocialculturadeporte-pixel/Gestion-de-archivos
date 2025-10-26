# docflow_backend/apps/documents/tasks/document_tasks.py

import base64
import logging

from celery import shared_task
from django.db import transaction

from ..models import DocumentVersion
from ..services.file_service import FileService

# Configura un logger para este módulo de tareas
logger = logging.getLogger(__name__)

# NOTA DE DISEÑO:
# Separamos el procesamiento del archivo en una tarea propia para desacoplarlo
# de la petición HTTP inicial. Esto hace la API increíblemente rápida y
# permite que el trabajo pesado se escale independientemente del servidor web.

@shared_task(
    bind=True,               # 'bind=True' pasa el objeto de la tarea (self) como primer argumento.
    autoretry_for=(Exception,), # Reintenta automáticamente en CUALQUIER excepción inesperada.
    retry_kwargs={'max_retries': 3, 'countdown': 60} # Reintenta 3 veces, esperando 60s entre reintentos.
)
def process_document_upload(self, version_id: int, file_content_b64: str):
    """
    Tarea asíncrona para procesar un archivo de una nueva versión de documento.

    Esta es la secuencia de operaciones robusta y transaccional:
    1.  Decodifica el contenido del archivo.
    2.  Instancia el servicio de archivos para interactuar con S3 y cifrado.
    3.  Calcula el hash SHA256 del contenido original para la integridad.
    4.  Sube el contenido cifrado a S3.
    5.  Actualiza el objeto DocumentVersion en la base de datos con el hash y el ID externo.

    Args:
        self (celery.Task): El objeto de la tarea, inyectado por `bind=True`.
        version_id (int): El ID de la DocumentVersion a procesar.
        file_content_b64 (str): El contenido del archivo original, codificado en base64.
    """
    logger.info(f"[TASK START] Processing document version ID: {version_id}")

    try:
        # Usamos `select_for_update` para bloquear la fila, previniendo condiciones de carrera
        # si por alguna razón dos tareas intentaran procesar la misma versión.
        with transaction.atomic():
            version = DocumentVersion.objects.select_for_update().get(id=version_id)

        # Si el archivo ya ha sido procesado (por un reintento exitoso anterior), no hacer nada más.
        if version.external_file_id:
            logger.warning(f"[TASK SKIP] Version ID {version_id} already has an external_file_id. Skipping.")
            return f"Version {version_id} already processed. Nothing to do."

    except DocumentVersion.DoesNotExist:
        logger.error(f"[TASK FAIL] DocumentVersion with ID {version_id} not found. The task will not be retried.")
        # No reintentamos si el objeto no existe, ya que nunca tendrá éxito.
        return f"Fatal: DocumentVersion with ID {version_id} does not exist."

    try:
        file_service = FileService()
        file_content = base64.b64decode(file_content_b64)

        # 1. Calcular Hash del contenido original
        file_hash = file_service.hash_content(file_content)

        # 2. Construir un nombre de archivo único para la nube
        # Formato: {document_code}.v{version_number}.enc
        doc = version.document
        cloud_filename = f"{doc.document_code}.v{version.version_number}.enc"

        # 3. Subir el archivo cifrado a S3
        external_id = file_service.upload_file(file_content, cloud_filename)

        # 4. Actualizar la base de datos
        # Esto es lo único que modifica el estado, por lo que si falla antes,
        # los reintentos son seguros.
        version.file_hash_sha256 = file_hash
        version.external_file_id = external_id
        version.save(update_fields=['file_hash_sha256', 'external_file_id'])

        logger.info(f"[TASK SUCCESS] Successfully processed version ID: {version_id}. S3 key: {external_id}")

        # Aquí podríamos disparar otras tareas, como la indexación en OpenSearch
        # o la extracción con Textract.
        # Por ejemplo: index_document_content.delay(version_id)

        return f"Successfully processed version {version_id}. File stored as {external_id}."

    except Exception as exc:
        # El decorador @shared_task se encargará de reintentar esto.
        # Loggeamos el error para tener visibilidad.
        logger.error(
            f"[TASK RETRY] An unexpected error occurred while processing version ID {version_id}. "
            f"Retry {self.request.retries}/{self.request.retries} in {self.request.countdown}s. "
            f"Error: {exc}"
        )
        raise exc # Volver a lanzar la excepción para que Celery la capture y reintente.
