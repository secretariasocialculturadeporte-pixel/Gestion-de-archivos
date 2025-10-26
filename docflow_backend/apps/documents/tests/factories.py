# docflow_backend/apps/documents/tests/factories.py
import factory
from factory.django import DjangoModelFactory
from apps.companies.models import Company
from apps.users.models import CustomUser
from ..models import Document, DocumentVersion, Process, DocumentType, ProcessType

class CompanyFactory(DjangoModelFactory):
    class Meta:
        model = Company

    name = factory.Faker('company')
    code = factory.Sequence(lambda n: f"C{n:03d}")

class UserFactory(DjangoModelFactory):
    class Meta:
        model = CustomUser

    username = factory.Faker('user_name')
    company = factory.SubFactory(CompanyFactory)
    role = CustomUser.Role.EDITOR # Un rol por defecto útil para las pruebas

# Y así sucesivamente para ProcessTypeFactory, ProcessFactory, DocumentTypeFactory...
# ...

class DocumentFactory(DjangoModelFactory):
    class Meta:
        model = Document

    company = factory.SubFactory(CompanyFactory)
    created_by = factory.SubFactory(UserFactory, company=factory.SelfAttribute('..company'))
    process = factory.SubFactory(Process)
    document_type = factory.SubFactory(DocumentType)
    sequence = 1
    document_code = "TEST-CODE-01"

class DocumentVersionFactory(DjangoModelFactory):
    class Meta:
        model = DocumentVersion

    document = factory.SubFactory(DocumentFactory)
    uploaded_by = factory.SubFactory(UserFactory, company=factory.SelfAttribute('..document.company'))
    title = factory.Faker('sentence')
    validity_year = 2024
