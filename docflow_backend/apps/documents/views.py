# docflow_backend/apps/documents/views.py

import base64
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404
from django.http import HttpResponse

# --- Importaciones de Modelos ---
from .models import Document, DocumentVersion, Process, ProcessType, DocumentType

# --- Importaciones de Serializers ---
from .serializers.document_serializers import *

# --- Importaciones de Lógica de Negocio y Seguridad ---
from .permissions.permissions import CanReadAndIsSameCompany
from .services.logic_services import DocumentCoordinatorService
from .services.file_service import FileService
from .tasks.document_tasks import process_document_upload
from apps.audit.services import AuditLogger
from apps.audit.models import AuditLog


class CompanyCatalogViewSet(viewsets.ReadOnlyModelViewSet):
    """

    ViewSet base para todos los modelos de catálogo.
    Asegura que solo se devuelvan los catálogos de la compañía del usuario.
    Son de solo lectura vía API; se gestionan en el panel de admin.
    """
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Filtra el queryset base por la compañía del usuario autenticado
        return self.queryset.filter(company=self.request.user.company)


class ProcessTypeViewSet(CompanyCatalogViewSet):
    queryset = ProcessType.objects.all()
    serializer_class = ProcessTypeSerializer


class ProcessViewSet(CompanyCatalogViewSet):
    queryset = Process.objects.all()
    serializer_class = ProcessSerializer

    def get_queryset(self):
        # Permite anidar: /api/processes/?process_type_id=<uuid>
        queryset = super().get_queryset()
        process_type_id = self.request.query_params.get('process_type_id')
        if process_type_id:
            queryset = queryset.filter(process_type_id=process_type_id)
        return queryset


class DocumentTypeViewSet(CompanyCatalogViewSet):
    queryset = DocumentType.objects.all()
    serializer_class = DocumentTypeSerializer


class DocumentViewSet(viewsets.ModelViewSet):
    """
    El ViewSet principal para gestionar Documentos y sus Versiones.
    """
    permission_classes = [permissions.IsAuthenticated, CanReadAndIsSameCompany]
    # El parser de MultiPart es necesario para manejar la subida de archivos
    parser_classes = [MultiPartParser, FormParser]

    def get_queryset(self):
        # El queryset siempre está filtrado por la compañía del usuario.
        # Prefetch_related optimiza masivamente las consultas al reducir el número de hits a la BD.
        return Document.objects.filter(company=self.request.user.company).prefetch_related('versions')

    def get_serializer_class(self):
        # Usa diferentes serializers para diferentes acciones (una práctica muy limpia)
        if self.action == 'list':
            return DocumentListSerializer
        if self.action == 'create':
            return DocumentCreateSerializer
        # 'retrieve', 'update', etc., usarán este
        return DocumentDetailSerializer

    def create(self, request, *args, **kwargs):
        """
        Sobrescribe el método `create` para orquestar la creación de un
        Documento y su primera versión a través del DocumentCoordinatorService.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        file_obj = request.data.get('file')
        if not file_obj:
            return Response({"file": "Este campo es requerido."}, status=status.HTTP_400_BAD_REQUEST)

        # Preparamos los datos para el servicio
        validated_data = serializer.validated_data
        validated_data['original_filename'] = file_obj.name
        file_content = file_obj.read()

        try:
            # La lógica compleja está en el servicio
            version = DocumentCoordinatorService.create_document_and_first_version(
                data=validated_data,
                user=request.user,
                file_content=file_content,
                request=request
            )

            # Disparamos la tarea asíncrona para procesar el archivo en segundo plano
            file_content_b64 = base64.b64encode(file_content).decode('utf-8')
            process_document_upload.delay(version.id, file_content_b64)

            # Devolvemos el documento principal recién creado, no la versión
            response_serializer = DocumentDetailSerializer(version.document)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)

        except Exception as e:
            # Manejo de errores genérico por si algo falla en el servicio
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['post'], serializer_class=DocumentVersionCreateSerializer)
    def create_version(self, request, pk=None):
        """
        Acción personalizada para subir una nueva versión de un documento existente.
        URL: POST /api/documents/{document_uuid}/create_version/
        """
        document = self.get_object() # Obtiene y verifica los permisos del documento "padre"
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        file_obj = request.data.get('file')
        if not file_obj:
            return Response({"file": "Este campo es requerido."}, status=status.HTTP_400_BAD_REQUEST)

        validated_data = serializer.validated_data
        validated_data['original_filename'] = file_obj.name
        file_content = file_obj.read()

        try:
            version = DocumentCoordinatorService.create_new_version_for_document(
                document=document,
                data=validated_data,
                user=request.user,
                file_content=file_content,
                request=request
            )

            file_content_b64 = base64.b64encode(file_content).decode('utf-8')
            process_document_upload.delay(version.id, file_content_b64)

            response_serializer = DocumentDetailSerializer(version.document)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


    @action(detail=True, methods=['get'], url_path='versions/(?P<version_pk>\\d+)/download')
    def download_version(self, request, pk=None, version_pk=None):
        """
        Acción personalizada para descargar el archivo de una versión específica.
        URL: GET /api/documents/{document_uuid}/versions/{version_id}/download/
        """
        document = self.get_object()
        version = get_object_or_404(document.versions.all(), pk=version_pk)

        if not version.external_file_id:
            return Response(
                {"error": "El archivo de esta versión aún está siendo procesado o falló."},
                status=status.HTTP_404_NOT_FOUND
            )

        try:
            file_service = FileService()
            file_content = file_service.download_file(version.external_file_id)

            # Auditoría de la descarga
            AuditLogger.log(
                user=request.user,
                action=AuditLog.Action.VERSION_DOWNLOADED,
                request=request,
                details={'document_code': document.document_code, 'version_number': version.version_number}
            )

            # Preparamos la respuesta HTTP con el archivo
            response = HttpResponse(file_content, content_type='application/octet-stream')
            response['Content-Disposition'] = f'attachment; filename="{version.original_filename}"'
            return response

        except FileNotFoundError:
            return Response({"error": "El archivo no se encontró en el almacenamiento."}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": f"No se pudo descifrar el archivo. {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
