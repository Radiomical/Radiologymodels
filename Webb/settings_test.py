"""Pruebas aisladas: no usan PostgreSQL, secrets/.env ni la SQLite local."""
from .settings_local import *

SECRET_KEY = "test-only-key-never-use-in-production"
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
ALLOWED_HOSTS = ["testserver", "localhost", "127.0.0.1"]
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
