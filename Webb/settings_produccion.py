"""Ajustes de la candidata antes de la activación. Nunca se usan en la web anterior."""
import json
import os
import re
import stat

from django.core.exceptions import ImproperlyConfigured

from .settings import *

# El código, los secretos y los estáticos recopilados ocupan directorios hermanos.
RAIZ_CANDIDATA = BASE_DIR.parent
PRIVADO = RAIZ_CANDIDATA / "privado"


def _configuracion():
    """Rechazar configuraciones ausentes, enlazadas, legibles por terceros o de otra cuenta."""
    ruta = PRIVADO / "conexion.json"
    try:
        for destino, modo, tipo in ((PRIVADO, 0o700, stat.S_ISDIR), (ruta, 0o600, stat.S_ISREG)):
            info = destino.lstat()
            if (not tipo(info.st_mode) or info.st_uid != os.geteuid()
                    or stat.S_IMODE(info.st_mode) != modo):
                raise ImproperlyConfigured("Revisar propietario y permisos de la configuración privada.")
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise ImproperlyConfigured("Falta la configuración privada de la candidata o es inválida.") from None
    campos = {"SECRET_KEY", "DB_NAME", "DB_USER", "DB_PASSWORD", "DB_HOST"}
    if (not isinstance(datos, dict) or set(datos) != campos
            or not all(isinstance(v, str) and v.strip() for v in datos.values())
            or len(datos["SECRET_KEY"]) < 50
            or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}\.postgres\.database\.azure\.com", datos["DB_HOST"])):
        raise ImproperlyConfigured("Configuración de la candidata incompleta o destino incorrecto.")
    return datos


_datos = _configuracion()
DEBUG = False
SECRET_KEY = _datos["SECRET_KEY"]
ALLOWED_HOSTS = ["radiologymodels.com", "www.radiologymodels.com"]
DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": _datos["DB_NAME"], "USER": _datos["DB_USER"], "PASSWORD": _datos["DB_PASSWORD"],
    "HOST": _datos["DB_HOST"], "PORT": "5432",
    "OPTIONS": {
        "sslmode": "verify-full", "sslrootcert": "/etc/ssl/certs/ca-certificates.crt",
        "connect_timeout": 8, "application_name": "radiologymodels_candidata",
        # Prevención de escrituras accidentales. No sustituye a los permisos del servidor.
        "options": "-c default_transaction_read_only=on",
    },
}}
del _datos

# El servidor solo debe admitir el socket de confianza. Nginx debe sustituir la
# cabecera del cliente por el esquema real antes de conectar este servicio.
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
# Bloquear la incrustación de respuestas Django. Los PDF se sirven por separado desde Nginx.
X_FRAME_OPTIONS = "DENY"
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True
SESSION_COOKIE_NAME = "rm_candidata_session"
CSRF_COOKIE_NAME = "rm_candidata_csrf"
EMAIL_BACKEND = "django.core.mail.backends.dummy.EmailBackend"
EMAIL_HOST_USER = EMAIL_HOST_PASSWORD = ""
# No activar HSTS desde una versión privada antes de revisar el dominio y sus subdominios.
SECURE_HSTS_SECONDS = 0

# Las migraciones originales importan ckeditor.fields.RichTextField. El paquete
# incluye únicamente un TextField compatible, sin editor ni recursos antiguos.
INSTALLED_APPS = [app for app in INSTALLED_APPS if app != "ckeditor"]
APPS_TIPTAP = ("TC", "blog", "cuestionario", "RM", "placa", "medicina", "MAS", "AVANCE")
TC_TIPTAP_LOCAL = FISICARM_TIPTAP_LOCAL = True
RESPALDOS_ARTICULOS = BASE_DIR / ".local" / "respaldos-articulos"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = RAIZ_CANDIDATA / "publico" / "static"
MEDIA_ROOT = RAIZ_CANDIDATA.parent / "webpage" / "Media"
# Los borradores permanecen en BASE_DIR/MediaPrivada, accesibles solo mediante Django.
for _privado in (PRIVADO, BASE_DIR / "MediaPrivada", BASE_DIR / ".local"):
    for _publico in (MEDIA_ROOT, STATIC_ROOT, *STATICFILES_DIRS):
        if (_privado.resolve().is_relative_to(_publico.resolve())
                or _publico.resolve().is_relative_to(_privado.resolve())):
            raise ImproperlyConfigured("Solapamiento entre directorios públicos y privados.")
