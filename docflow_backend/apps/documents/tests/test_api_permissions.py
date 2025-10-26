# docflow_backend/apps/documents/tests/test_api_permissions.py

import pytest
from rest_framework.test import APIClient
from rest_framework import status
from apps.companies.models import Company
from apps.users.models import CustomUser

@pytest.fixture
def api_client():
    """Fixture de Pytest para crear un cliente de API sin autenticación."""
    return APIClient()

@pytest.fixture
def create_users_and_company():
    """Fixture para crear una compañía y usuarios con diferentes roles."""
    company = Company.objects.create(name="Secure Company", code="SEC")
    editor = CustomUser.objects.create_user("editor", "pass", company=company, role=CustomUser.Role.EDITOR)
    viewer = CustomUser.objects.create_user("viewer", "pass", company=company, role=CustomUser.Role.VIEWER)

    company2 = Company.objects.create(name="Other Company", code="OTH")
    other_user = CustomUser.objects.create_user("other", "pass", company=company2, role=CustomUser.Role.EDITOR)

    return {"editor": editor, "viewer": viewer, "other_user": other_user}

@pytest.mark.django_db
class TestDocumentAPIPermissions:

    def test_unauthenticated_user_is_denied(self, api_client):
        """Un usuario anónimo no debe poder acceder a ningún endpoint."""
        response = api_client.get('/api/documents/')
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_viewer_can_list_documents(self, api_client, create_users_and_company):
        """Un usuario 'Viewer' puede listar documentos."""
        viewer = create_users_and_company['viewer']
        api_client.force_authenticate(user=viewer)

        response = api_client.get('/api/documents/')
        assert response.status_code == status.HTTP_200_OK

    def test_viewer_cannot_create_documents(self, api_client, create_users_and_company):
        """Un usuario 'Viewer' NO PUEDE crear documentos."""
        viewer = create_users_and_company['viewer']
        api_client.force_authenticate(user=viewer)

        # Datos para un POST
        post_data = {
            'title': 'Attempt to create doc',
            # ... otros datos necesarios
        }
        response = api_client.post('/api/documents/', data=post_data)

        # Debe ser denegado por los permisos de la API
        assert response.status_code == status.HTTP_403_FORBIDDEN

    def test_editor_can_create_documents(self, api_client, create_users_and_company):
        """Un usuario 'Editor' SÍ PUEDE crear documentos. (Prueba Simplificada)"""
        editor = create_users_and_company['editor']
        api_client.force_authenticate(user=editor)

        # Aquí simularíamos un POST válido. Esperaríamos un 201 (Created) o 400 (Bad Request) si faltan datos,
        # pero NUNCA un 403 (Forbidden).
        post_data = {} # Simula una petición incompleta
        response = api_client.post('/api/documents/', data=post_data)
        assert response.status_code != status.HTTP_403_FORBIDDEN

    def test_user_cannot_access_other_company_documents(self, api_client, create_users_and_company):
        """Un usuario no puede ver documentos de otra compañía, incluso con un GET."""
        from .factories import DocumentVersionFactory

        # Creamos un documento que pertenece a la compañía "Secure Company"
        editor = create_users_and_company['editor']
        doc_version = DocumentVersionFactory(document__company=editor.company)

        # Autenticamos como un usuario de "Other Company"
        other_user = create_users_and_company['other_user']
        api_client.force_authenticate(user=other_user)

        # El usuario "other" intenta acceder al documento de la primera compañía
        url = f'/api/documents/{doc_version.document.id}/'
        response = api_client.get(url)

        # La lógica `has_object_permission` en `CanReadAndIsSameCompany` debería resultar en un 404,
        # ya que el queryset base en la vista ya filtra por compañía, por lo que el objeto no se encuentra.
        assert response.status_code == status.HTTP_404_NOT_FOUND
