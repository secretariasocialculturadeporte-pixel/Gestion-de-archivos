# docflow_backend/apps/documents/services/file_service.py
import hashlib
import logging

import boto3
from botocore.exceptions import ClientError
from cryptography.fernet import Fernet
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured

# Configura un logger específico para este servicio
logger = logging.getLogger(__name__)

class FileService:
    """
    Servicio encapsulado para manejar toda la lógica de archivos:
    - Cifrado y Descifrado
    - Interacción con el proveedor de almacenamiento en la nube (AWS S3)
    """

    def __init__(self):
        # Validar configuración al iniciar
        if not all([settings.ENCRYPTION_KEY, settings.AWS_STORAGE_BUCKET_NAME]):
            raise ImproperlyConfigured("ENCRYPTION_KEY and AWS_STORAGE_BUCKET_NAME must be set.")

        self.fernet = Fernet(settings.ENCRYPTION_KEY.encode())
        self.bucket_name = settings.AWS_STORAGE_BUCKET_NAME

        # El cliente S3 se inicializará con credenciales del entorno
        # (idealmente, un Rol de IAM si se corre en ECS/EC2)
        self.s3_client = boto3.client(
            's3',
            region_name=settings.AWS_S3_REGION_NAME,
        )

    def hash_content(self, content: bytes) -> str:
        """
        Calcula el hash SHA256 de un contenido en bytes para la auditoría de integridad.
        """
        sha256 = hashlib.sha256()
        sha256.update(content)
        return sha256.hexdigest()

    def _encrypt(self, content: bytes) -> bytes:
        """Método privado para cifrar el contenido."""
        return self.fernet.encrypt(content)

    def _decrypt(self, encrypted_content: bytes) -> bytes:
        """Método privado para descifrar el contenido."""
        return self.fernet.decrypt(encrypted_content)

    def upload_file(self, file_content: bytes, cloud_filename: str) -> str:
        """
        Cifra y sube el contenido de un archivo a S3.

        Args:
            file_content: Los bytes crudos del archivo original.
            cloud_filename: El nombre/clave del objeto que se creará en S3 (ej: 'OP-RES-IT-01.v1.enc').

        Returns:
            La clave del objeto en S3 si tiene éxito.

        Raises:
            RuntimeError: Si la subida falla.
        """
        try:
            encrypted_content = self._encrypt(file_content)
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=cloud_filename,
                Body=encrypted_content,
                # Medidas de seguridad adicionales en S3
                ServerSideEncryption='AES256'
            )
            logger.info(f"Successfully uploaded file to S3: s3://{self.bucket_name}/{cloud_filename}")
            return cloud_filename
        except ClientError as e:
            logger.error(f"Failed to upload file to S3 s3://{self.bucket_name}/{cloud_filename}. Error: {e}")
            raise RuntimeError(f"Could not upload file to S3: {e.response.get('Error', {}).get('Message')}")

    def download_file(self, file_key: str) -> bytes:
        """
        Descarga un objeto desde S3 y lo descifra.

        Args:
            file_key: La clave del objeto a descargar.

        Returns:
            Los bytes descifrados y crudos del archivo original.

        Raises:
            FileNotFoundError: Si el objeto no existe en S3.
        """

        try:
            logger.info(f"Downloading file from S3: s3://{self.bucket_name}/{file_key}")
            s3_object = self.s3_client.get_object(Bucket=self.bucket_name, Key=file_key)
            encrypted_content = s3_object['Body'].read()
            return self._decrypt(encrypted_content)
        except ClientError as e:
            if e.response['Error']['Code'] == "NoSuchKey":
                logger.error(f"File not found in S3: s3://{self.bucket_name}/{file_key}")
                raise FileNotFoundError(f"File not found in S3 bucket.")
            else:
                logger.error(f"Failed to download file from S3 s3://{self.bucket_name}/{file_key}. Error: {e}")
                raise
