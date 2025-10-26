# docflow_backend/apps/documents/services/logic_services.py
from typing import Dict, Any

from django.db import transaction

from apps.audit.services import AuditLogger
from apps.audit.models import AuditLog
from apps.users.models import CustomUser
from ..models import Document, DocumentVersion, Process, DocumentType
from .file_service import FileService


class DocumentCoordinatorService:
    """
    Servicio de alto nivel para orquestar la lógica de negocio de documentos.
    Utiliza un patrón transaccional para garantizar la integridad de los datos.
    """

    @staticmethod
    def _get_next_sequence(company, process, doc_type) -> int:
        """Calcula el siguiente número de secuencia para un nuevo concepto de documento."""
        last_doc = Document.objects.filter(
            company=company, process=process, document_type=doc_type
        ).order_by('-sequence').first()
        return (last_doc.sequence + 1) if last_doc else 1

    @staticmethod
    def _generate_code(process, doc_type, sequence) -> str:
        """Construye el código del documento siguiendo el instructivo."""
        tp_code = process.process_type.code
        ppp_code = process.code
        dd_code = doc_type.code
        seq_padded = f"{sequence:02d}"
        return f"{tp_code}-{ppp_code}-{dd_code}-{seq_padded}"

    @classmethod
    @transaction.atomic
    def create_document_and_first_version(
        cls, *, data: Dict[str, Any], user: CustomUser, file_content: bytes, request
    ) -> DocumentVersion:
        """
        Crea un Documento "contenedor" y su primera versión de forma atómica.
        Orquesta el guardado de metadatos, el procesamiento del archivo y la auditoría.

        Args:
            data: Diccionario validado del serializer (title, validity_year, process, document_type, original_filename).
            user: El usuario que realiza la acción.
            file_content: Los bytes crudos del archivo subido.
            request: El objeto request de la vista, para la auditoría.

        Returns:
            La instancia de DocumentVersion recién creada (antes del procesamiento asíncrono del archivo).
        """
        # 1. Crear el Documento 'contenedor'
        process = data['process']
        doc_type = data['document_type']
        sequence = cls._get_next_sequence(user.company, process, doc_type)
        doc_code = cls._generate_code(process, doc_type, sequence)

        doc = Document.objects.create(
            company=user.company,
            process=process,
            document_type=doc_type,
            sequence=sequence,
            document_code=doc_code,
            created_by=user
        )

        # 2. Crear la primera DocumentVersion
        initial_version = DocumentVersion.objects.create(
            document=doc,
            version_number=1,
            title=data['title'],
            validity_year=data['validity_year'],
            uploaded_by=user,
            original_filename=data['original_filename']
        )

        # 3. Disparar el procesamiento del archivo (aquí se podría llamar a una tarea Celery)
        # Por ahora, para simplificar, llamaremos directamente al FileService, pero idealmente sería asíncrono.

        # Opcional: Esto sería una llamada síncrona, en una implementación real iría en un Celery task.
        # file_service = FileService()
        # hash_val = file_service.hash_content(file_content)
        # cloud_filename = f"{doc_code}.v1.enc"
        # external_id = file_service.upload_file(file_content, cloud_filename)
        # initial_version.file_hash_sha256 = hash_val
        # initial_version.external_file_id = external_id
        # initial_version.save()

        # 4. Registrar en Auditoría
        AuditLogger.log(
            user=user,
            action=AuditLog.Action.DOCUMENT_CREATED,
            request=request,
            company=user.company,
            details={
                'document_id': str(doc.id),
                'document_code': doc.document_code,
                'version_id': initial_version.id,
                'version_number': 1,
                'title': initial_version.title
            }
        )

        return initial_version

    @classmethod
    @transaction.atomic
    def create_new_version_for_document(
        cls, *, document: Document, data: Dict[str, Any], user: CustomUser, file_content: bytes, request
    ) -> DocumentVersion:
        """
        Crea una nueva versión para un documento existente.
        """
        # 1. Determinar el nuevo número de versión
        latest_version = document.versions.latest('version_number')
        new_version_number = latest_version.version_number + 1

        # 2. Crear el nuevo objeto DocumentVersion
        new_version = DocumentVersion.objects.create(
            document=document,
            version_number=new_version_number,
            title=data['title'],
            validity_year=data['validity_year'],
            uploaded_by=user,
            original_filename=data['original_filename']
        )

        # 3. Disparar el procesamiento del archivo (sincrónico o asincrónico como arriba)

        # 4. Registrar en Auditoría
        AuditLogger.log(
            user=user,
            action=AuditLog.Action.VERSION_UPLOADED,
            request=request,
            company=user.company,
            details={
                'document_id': str(document.id),
                'document_code': document.document_code,
                'new_version_id': new_version.id,
                'new_version_number': new_version.version_number,
                'title': new_version.title
            }
        )

        return new_version
