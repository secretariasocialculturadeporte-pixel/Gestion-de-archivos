# docflow_backend/apps/documents/tests/test_logic_services.py

import pytest
from ..models import Document
from ..services.logic_services import DocumentCoordinatorService
from apps.companies.models import Company
from apps.users.models import CustomUser

# La anotación de pytest marca que esta función necesita acceso a la BD.
# `pytest` se encargará de crear una BD de prueba y limpiarla.
@pytest.mark.django_db
def test_create_document_generates_correct_code():
    """
    Prueba unitaria para verificar que la lógica de generación de código funciona
    y que la secuencia se incrementa correctamente.
    """
    # 1. PREPARACIÓN (Arrange)
    company = Company.objects.create(name="Test Company", code="TC")
    user = CustomUser.objects.create_user(
        username="testuser", password="password", company=company, role=CustomUser.Role.EDITOR
    )
    # Crea la estructura de catálogos necesaria
    proc_type = ProcessType.objects.create(company=company, name="Operations", code="OP")
    proc = Process.objects.create(company=company, process_type=proc_type, name="Reservations", code="RES")
    doc_type = DocumentType.objects.create(company=company, name="Itinerary", code="IT")

    # Datos de entrada para el servicio
    service_data = {
        'title': 'My First Itinerary',
        'validity_year': 2024,
        'process': proc,
        'document_type': doc_type,
        'original_filename': 'test.pdf'
    }
    file_content = b'this is a test file'

    # 2. ACCIÓN (Act) - Llamamos al servicio para crear el primer documento
    first_version = DocumentCoordinatorService.create_document_and_first_version(
        data=service_data, user=user, file_content=file_content, request=None
    )

    # 3. ASERCIÓN (Assert)
    # Verificamos que el documento y el código sean correctos
    first_doc = first_version.document
    assert Document.objects.count() == 1
    assert first_doc.document_code == "OP-RES-IT-01"
    assert first_doc.sequence == 1
    assert first_version.version_number == 1

    # 4. ACCIÓN 2 - Creamos un SEGUNDO documento del mismo tipo
    service_data_2 = service_data.copy()
    service_data_2['title'] = 'My Second Itinerary'

    second_version = DocumentCoordinatorService.create_document_and_first_version(
        data=service_data_2, user=user, file_content=file_content, request=None
    )

    # 5. ASERCIÓN 2 - Verificamos que la secuencia se haya incrementado
    second_doc = second_version.document
    assert Document.objects.count() == 2
    assert second_doc.document_code == "OP-RES-IT-02"
    assert second_doc.sequence == 2
