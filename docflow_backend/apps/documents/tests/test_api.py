# docflow_backend/apps/documents/tests/test_api.py
import pytest
from rest_framework.test import APIClient
from rest_framework import status
from .factories import UserFactory, DocumentVersionFactory

@pytest.mark.django_db
class TestDocumentAPI:

    def test_viewer_cannot_create_document(self):
        """
        Verifica que la seguridad a nivel de API impida a un VIEWERR crear un documento.
        """
        viewer = UserFactory(role='VIEWER')
        client = APIClient()
        client.force_authenticate(user=viewer)

        # Preparamos los datos mínimos para el POST
        post_data = {
            'title': 'Test Document by Viewer',
            'validity_year': 2024,
            # Faltarían process_id, document_type_id, y el archivo,
            # pero el chequeo de permisos ocurre antes de la validación del serializador.
        }

        response = client.post('/api/documents/', data=post_data)

        # El permiso `CanReadAndIsSameCompany` (que usa `IsAdminOrEditor`) debe denegar la acción.
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_user_cannot_access_other_company_document(self):
        """
        Prueba fundamental de multi-tenancy: Un usuario no puede ver documentos
        de otra compañía, incluso si conoce su ID.
        """
        user_a = UserFactory()

        # Crea un documento que pertenece a una compañía COMPLETAMENTE diferente
        other_version = DocumentVersionFactory()

        client = APIClient()
        client.force_authenticate(user=user_a)

        # Intenta acceder al documento de la otra compañía
        url = f"/api/documents/{other_version.document.id}/"
        response = client.get(url)

        # La política de permisos debe denegarlo
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_document_download(self, mocker):
        """
        Prueba la descarga de un archivo, mockeando el servicio de S3.
        """
        # Usamos `mocker` de `pytest-mock` para reemplazar el FileService
        mock_download = mocker.patch(
            'apps.documents.services.file_service.FileService.download_file',
            return_value=b"fake file content"
        )

        version = DocumentVersionFactory(external_file_id="some-id.enc", original_filename="report.pdf")
        client = APIClient()
        client.force_authenticate(user=version.uploaded_by)

        url = f"/api/documents/{version.document.id}/versions/{version.id}/download/"
        response = client.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert response.content == b"fake file content"
        assert response.headers['Content-Disposition'] == 'attachment; filename="report.pdf"'

        # Verifica que nuestro mock fue llamado
        mock_download.assert_called_once_with("some-id.enc")
