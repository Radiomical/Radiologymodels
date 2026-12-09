"""Perfil de permisos para la candidata. Conserva el bloqueo de escritura en PostgreSQL."""
from .settings_produccion import *

# Los almacenes explícitos de borradores heredan estos permisos privados.
FILE_UPLOAD_PERMISSIONS = 0o600
FILE_UPLOAD_DIRECTORY_PERMISSIONS = 0o700

# Los medios públicos necesitan lectura y recorrido por www-data, nunca escritura.
# Separamos el almacén por defecto para no abrir MediaPrivada ni las copias editoriales.
STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
        "OPTIONS": {"file_permissions_mode": 0o640, "directory_permissions_mode": 0o750},
    },
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
