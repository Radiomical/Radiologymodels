"""Configuración exclusiva del ensayo histórico. No se monta ningún .env."""
import os
import secrets

from Webb.settings import *

SECRET_KEY = secrets.token_urlsafe(48)
DEBUG = False
ALLOWED_HOSTS = ["proxy", "localhost", "127.0.0.1", "testserver"]
DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql", "HOST": "db", "PORT": "5432",
    "NAME": "ensayo", "USER": "ensayo", "PASSWORD": os.environ["CLAVE_ENSAYO"],
    "OPTIONS": {"connect_timeout": 5},
}}
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = "/recursos/static"
MEDIA_ROOT = "/recursos/Media"
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
# Reproducir la edición local únicamente en la réplica aislada de Física RM.
FISICARM_CKEDITOR_LOCAL = os.environ.get("ENSAYO_FISICA") == "1"
