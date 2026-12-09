"""Perfil desechable de 8.6. Se carga solo en el proceso de ensayo."""
import os
import socket
import sys
from pathlib import Path


def bloquear_red(evento, argumentos):
    # Incluso si una vista intenta llamar a una integración, Django solo usa Unix y SQLite.
    if evento == "socket.getaddrinfo" or (
        evento == "socket.connect" and argumentos[0].family != socket.AF_UNIX
    ):
        raise PermissionError("Red externa deshabilitada en la vista previa.")


sys.addaudithook(bloquear_red)
from Webb.settings import *  # noqa: E402,F403

TEMPORAL = Path(__file__).resolve().parent
SECRET_KEY = os.environ["CLAVE_PREVIA"]
ALLOWED_HOSTS = ["127.0.0.1", "testserver"]
DEBUG = False
INSTALLED_APPS = [app for app in INSTALLED_APPS if app != "ckeditor"]
APPS_TIPTAP = ("TC", "blog", "cuestionario", "RM", "placa", "medicina", "MAS", "AVANCE")
TC_TIPTAP_LOCAL = FISICARM_TIPTAP_LOCAL = True
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": TEMPORAL / "ensayo.sqlite3"}}
EMAIL_BACKEND = "django.core.mail.backends.dummy.EmailBackend"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = Path(os.environ["RECURSOS_PREVIA"])
MEDIA_ROOT = TEMPORAL / "Media"
RESPALDOS_ARTICULOS = TEMPORAL / "respaldos"
SESSION_COOKIE_NAME = "sesion_ensayo_rm"
CSRF_COOKIE_NAME = "csrf_ensayo_rm"
