"""Settings for the local development server."""

from django.core.management.utils import get_random_secret_key

from .settings import *

SECRET_KEY = get_random_secret_key()
DEBUG = True
# Los pilotos se activan por separado y solo en desarrollo y pruebas.
TC_TIPTAP_LOCAL = True
RESPALDOS_ARTICULOS = BASE_DIR / ".local" / "respaldos-articulos"
# Cada aplicación puede volver al formulario anterior de forma independiente.
APPS_TIPTAP = ("TC", "blog", "cuestionario", "RM", "placa", "medicina", "MAS", "AVANCE")
FISICARM_TIPTAP_LOCAL = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost", "[::1]"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / ".local" / "radiologymodels.sqlite3",
    }
}

STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / ".local" / "collected-static"
EMAIL_BACKEND = "django.core.mail.backends.dummy.EmailBackend"
