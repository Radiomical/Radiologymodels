"""Configuración exclusiva de los dos Gunicorn del ensayo de retorno."""
import os
from pathlib import Path

if os.environ["VERSION_RM"] == "anterior":
    from Webb.settings import *
else:
    from ajustes_previa import *

SECRET_KEY = os.environ["CLAVE_PREVIA"]
ALLOWED_HOSTS = ["testserver", "radiologymodels.com"]
DEBUG = False
EMAIL_BACKEND = "django.core.mail.backends.dummy.EmailBackend"
MEDIA_ROOT = Path("/tmp/Media")
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql", "HOST": "/tmp", "PORT": "5432",
    "NAME": "ensayo", "USER": "postgres",
}}
# La prueba del ORM usa transacciones reversibles. Los dos servidores HTTP solo leen.
if os.environ.get("SERVIDOR_RM") == "1":
    DATABASES["default"]["OPTIONS"] = {"options": "-c default_transaction_read_only=on"}
