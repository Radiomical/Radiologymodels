"""Perfil exclusivo del servicio nuevo tras aprobar el paso a escritura."""
import json
from Webb.settings_archivos import *

# La unidad monta la configuración de control en lectura, separada del código.
# Las sesiones de la candidata siguen usando su propia clave y sus propias cookies.
DATABASES["default"]["OPTIONS"] = dict(DATABASES["default"]["OPTIONS"])
del DATABASES["default"]["OPTIONS"]["options"]
_correo = PRIVADO / "correo.json"
if (_correo.is_symlink() or _correo.stat().st_uid != os.geteuid()
        or stat.S_IMODE(_correo.stat().st_mode) != 0o600):
    raise ImproperlyConfigured("Permisos de correo incorrectos.")
_config = json.loads(_correo.read_text(encoding="utf-8"))
for _nombre in ("EMAIL_BACKEND", "EMAIL_HOST", "EMAIL_PORT", "EMAIL_HOST_USER", "EMAIL_HOST_PASSWORD",
                "EMAIL_USE_TLS", "EMAIL_USE_SSL", "DEFAULT_FROM_EMAIL", "SERVER_EMAIL"):
    globals()[_nombre] = _config[_nombre]
EMAIL_TIMEOUT = 15
del _config
