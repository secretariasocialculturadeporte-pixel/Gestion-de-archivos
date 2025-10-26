# DocFlow - Gestión Documental Inteligente

[![Estado del Pipeline](https://github.com/tu-usuario/docflow_monorepo/actions/workflows/deploy.yml/badge.svg)](https://github.com/tu-usuario/docflow_monorepo/actions)
[![Licencia](https://img.shields.io/badge/Licencia-MIT-blue.svg)](https://opensource.org/licenses/MIT)

**DocFlow** es una plataforma de software como servicio (SaaS) diseñada para transformar la gestión documental de las empresas turísticas en un activo estratégico, seguro y auditable.

## ✨ Características Principales

*   **Gestión Documental Centralizada:** Almacena y organiza todos tus documentos en un único lugar seguro.
*   **Codificación Automática:** Genera códigos de identificación únicos basados en reglas de negocio personalizables (procesos, tipos de documento, etc.).
*   **Seguridad Multi-capa:** Cifrado en reposo y en tránsito, roles y permisos granulares, y un log de auditoría completo.
*   **Búsqueda Inteligente:** Búsqueda de texto completo dentro del contenido de los archivos PDF y Word.
*   **Versionado de Documentos:** Mantén un historial completo de cada cambio en tus documentos.
*   **Infraestructura como Código:** Despliegue 100% automatizado y reproducible en AWS con Terraform y Docker.

## 🚀 Puesta en Marcha (Entorno de Desarrollo Local)

Este proyecto utiliza Docker y Docker Compose para orquestar el entorno de desarrollo. Asegúrate de tenerlos instalados en tu sistema.

### 1. Pre-requisitos

*   [Docker](https://docs.docker.com/get-docker/)
*   [Docker Compose](https://docs.docker.com/compose/install/)

### 2. Configuración del Entorno

1.  **Clonar el repositorio:**
    ```bash
    git clone https://github.com/tu-usuario/docflow_monorepo.git
    cd docflow_monorepo
    ```

2.  **Configurar las variables de entorno del Backend:**
    *   Navega a la carpeta `docflow_backend/`.
    *   Copia el archivo de ejemplo: `cp .env.example .env`
    *   Edita el archivo `.env` y rellena las variables, especialmente `POSTGRES_USER`, `POSTGRES_PASSWORD` y `POSTGRES_DB`. Estas deben coincidir con las que se usarán en `docker-compose.yml`.
    *   Genera una nueva `SECRET_KEY` y una `ENCRYPTION_KEY`. Los comandos para hacerlo están en el propio `.env.example`.

### 3. Levantar el Entorno

Desde el directorio raíz del proyecto (`docflow_monorepo/`), ejecuta:

```bash
docker-compose up --build
```
