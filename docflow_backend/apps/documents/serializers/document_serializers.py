# docflow_backend/apps/documents/serializers/document_serializers.py
from rest_framework import serializers
from ..models import Document, DocumentVersion, Process, DocumentType, ProcessType
from apps.users.serializers.user_serializer import UserSerializer

# ===============================================================
# SERIALIZADORES PARA LOS CATÁLOGOS
# ===============================================================

class ProcessTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProcessType
        fields = ['id', 'name', 'code']

class ProcessSerializer(serializers.ModelSerializer):
    # Anidamos el tipo de proceso para dar más contexto
    process_type = ProcessTypeSerializer(read_only=True)

    class Meta:
        model = Process
        fields = ['id', 'name', 'code', 'process_type']

class DocumentTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentType
        fields = ['id', 'name', 'code']

# ===============================================================
# SERIALIZADORES PARA VERSIONES DE DOCUMENTOS
# ===============================================================

class DocumentVersionSerializer(serializers.ModelSerializer):
    """
    Serializer para representar una única versión de un documento.
    """
    uploaded_by = UserSerializer(read_only=True)

    class Meta:
        model = DocumentVersion
        fields = [
            'id',
            'version_number',
            'title',
            'validity_year',
            'original_filename',
            'file_hash_sha256',
            'external_file_id', # Se muestra para depuración, pero no se debe poder editar
            'uploaded_by',
            'uploaded_at',
        ]
        read_only_fields = ['version_number', 'file_hash_sha256', 'external_file_id', 'uploaded_by', 'uploaded_at']

# ===============================================================
# SERIALIZADORES PARA EL DOCUMENTO "CONTENEDOR"
# ===============================================================

class DocumentListSerializer(serializers.ModelSerializer):
    """
    Serializer optimizado para las listas de documentos.
    Muestra información clave y los detalles de la última versión.
    """
    process = ProcessSerializer(read_only=True)
    document_type = DocumentTypeSerializer(read_only=True)
    latest_version = DocumentVersionSerializer(read_only=True)

    class Meta:
        model = Document
        fields = ['id', 'document_code', 'process', 'document_type', 'latest_version']

    def to_representation(self, instance):
        # El queryset de la vista debería pre-cargar la última versión,
        # pero esto asegura que la data correcta se adjunte.
        data = super().to_representation(instance)
        # La propiedad 'latest_version' se podría definir en el modelo para optimizar
        latest_version = instance.versions.order_by('-version_number').first()
        if latest_version:
            data['latest_version'] = DocumentVersionSerializer(latest_version).data
        else:
            data['latest_version'] = None
        return data


class DocumentDetailSerializer(DocumentListSerializer):
    """
    Serializer para la vista de detalle de un documento.
    Muestra la lista completa de todas las versiones históricas.
    """
    versions = DocumentVersionSerializer(many=True, read_only=True)
    created_by = UserSerializer(read_only=True)

    class Meta(DocumentListSerializer.Meta):
        fields = DocumentListSerializer.Meta.fields + ['versions', 'created_by', 'created_at']

# ===============================================================
# SERIALIZADORES DE ENTRADA (PARA CREAR/ACTUALIZAR)
# ===============================================================

class DocumentCreateSerializer(serializers.Serializer):
    """
    Serializer de ENTRADA para crear un Documento Y su primera versión.
    No está ligado a un modelo, solo define y valida los campos necesarios.
    """

    # Validar que los campos existan y pertenezcan a la compañía del usuario.
    title = serializers.CharField(max_length=255, required=True)
    validity_year = serializers.IntegerField(required=True, min_value=2000, max_value=2100)

    process = serializers.PrimaryKeyRelatedField(
        queryset=Process.objects.all(), required=True
    )
    document_type = serializers.PrimaryKeyRelatedField(
        queryset=DocumentType.objects.all(), required=True
    )
    # El archivo será manejado directamente en la vista (no en el serializer)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtra dinámicamente los querysets de los campos anidados para que
        # el validador solo considere como válidas las opciones de la compañía del usuario.
        request = self.context.get('request', None)
        if request and hasattr(request, 'user') and request.user.is_authenticated:
            company = request.user.company
            self.fields['process'].queryset = Process.objects.filter(company=company)
            self.fields['document_type'].queryset = DocumentType.objects.filter(company=company)


class DocumentVersionCreateSerializer(serializers.Serializer):
    """
    Serializer de ENTRADA para crear una nueva versión de un documento existente.
    """
    title = serializers.CharField(max_length=255, required=True)
    validity_year = serializers.IntegerField(required=True, min_value=2000, max_value=2100)
    # No necesita process ni document_type, ya que estos se heredan del Document "padre".
