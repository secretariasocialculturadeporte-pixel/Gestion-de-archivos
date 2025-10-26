# docflow_backend/config/settings.py

import os
from pathlib import Path
from datetime import timedelta
import dj_database_url
from dotenv import load_dotenv

# --- 1. Configuración Base ---

# Carga las variables de entorno desde un archivo .env (para desarrollo local)
load_dotenv()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# La SECRET_KEY NUNCA debe estar en el código. Se lee desde el entorno.
SECRET_KEY = os.environ.get('SECRET_KEY')

# DEBUG se debe establecer a 'False' en producción.
# El '== "True"' es una forma segura de manejar el string.
DEBUG = os.environ.get('DEBUG', 'False') == 'True'

# Define qué hosts pueden acceder a la aplicación.
# En producción, pon aquí tu dominio. '*' es inseguro excepto en ciertos casos.
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '127.0.0.1,localhost').split(',')

# --- 2. Aplicaciones ---

# Las aplicaciones que componen el proyecto.
INSTALLED_APPS = [
    # Django Core Apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-Party Apps
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'django_prometheus',

    # Nuestras Apps
    # (El prefijo 'apps.' coincide con la estructura de directorios)
    'apps.companies.apps.CompaniesConfig',
    'apps.users.apps.UsersConfig',
    'apps.audit.apps.AuditConfig',
    'apps.documents.apps.DocumentsConfig',
]

# --- 3. Middleware ---

# El orden del middleware es importante.
MIDDLEWARE = [
    # Métricas de Prometheus (debe ir de los primeros)
    'django_prometheus.middleware.PrometheusBeforeMiddleware',

    # Seguridad de Django
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware', # Para servir archivos estáticos eficientemente
    'django.contrib.sessions.middleware.SessionMiddleware',

    # CORS (debe ir antes de CommonMiddleware)
    'corsheaders.middleware.CorsMiddleware',

    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',

    # Métricas de Prometheus (y de los últimos)
    'django_prometheus.middleware.PrometheusAfterMiddleware',
]

# --- 4. Configuración del Proyecto (URLs, WSGI, ASGI) ---

ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

# --- 5. Plantillas (Templates) ---

# Usado principalmente por el admin de Django en este proyecto
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

# --- 6. Bases de Datos ---

# Usamos dj_database_url para parsear la URL de la base de datos desde
# una sola variable de entorno. Esto es flexible y soporta Postgres, etc.
# DATABASE_URL="postgres://user:pass@host:port/dbname"
DATABASE_URL = os.environ.get('DATABASE_URL')
if not DATABASE_URL:
    # Fallback para desarrollo local con SQLite si no se define DATABASE_URL
    DATABASE_URL = 'sqlite:///' + os.path.join(BASE_DIR, 'db.sqlite3')

DATABASES = {
    'default': dj_database_url.config(default=DATABASE_URL, conn_max_age=600)
}

# --- 7. Autenticación y Usuarios ---

# Define nuestro modelo de usuario personalizado como el modelo de autenticación.
AUTH_USER_MODEL = 'users.CustomUser'

# Hashers de contraseñas (el orden importa, el primero es el por defecto)
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.Argon2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
    'django.contrib.auth.hashers.BCryptSHA256PasswordHasher',
]

# ... (Configuración de validadores de contraseña)

# --- 8. Internacionalización (I18n) ---
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# --- 9. Archivos Estáticos y Media ---
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
# Configuración extra para WhiteNoise
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# --- 10. Configuración del Django REST Framework (DRF) ---
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_RENDERER_CLASSES': (
        'rest_framework.renderers.JSONRenderer',
    ),
    # Añadimos un throttle para limitar el número de peticiones y prevenir abusos
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/day',
        'user': '1000/day'
    },
}
# Solo mostramos el navegador de la API de DRF en modo DEBUG
if DEBUG:
    REST_FRAMEWORK['DEFAULT_RENDERER_CLASSES'] += ('rest_framework.renderers.BrowsableAPIRenderer',)

# --- 11. Configuración de Simple JWT ---
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=15),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
    'ROTATE_REFRESH_TOKENS': True, # Para mayor seguridad
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
}

# --- 12. Configuración de CORS (Cross-Origin Resource Sharing) ---
# Define qué orígenes (frontends) pueden hacer peticiones a nuestra API
CORS_ALLOWED_ORIGINS = os.environ.get('CORS_ALLOWED_ORIGINS', 'http://localhost:3000,http://127.0.0.1:3000').split(',')
CORS_ALLOW_CREDENTIALS = True

# --- 13. Configuración de Celery ---
CELERY_BROKER_URL = os.environ.get('CELERY_BROKER_URL', 'redis://localhost:6379/0')
CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = TIME_ZONE

# --- 14. Configuración Específica de la Aplicación ---
# Aquí van variables de entorno de nuestros servicios
ENCRYPTION_KEY = os.environ.get('ENCRYPTION_KEY')
AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY')
AWS_STORAGE_BUCKET_NAME = os.environ.get('AWS_STORAGE_BUCKET_NAME')
AWS_S3_REGION_NAME = os.environ.get('AWS_S3_REGION_NAME', 'us-east-1')

# --- 15. Default primary key field type ---
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
