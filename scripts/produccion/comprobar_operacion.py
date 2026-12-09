"""Comprobaciones del perfil de operación como usuario de Gunicorn. No envía correo."""
import os
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
import sys
import django


def verificar():
    django.setup()
    from django.conf import settings
    from django.core.files.base import ContentFile
    from django.core.files.storage import default_storage
    from django.core.mail import get_connection
    from django.db import connection, transaction
    from django.urls import reverse
    from django.test import Client
    from django_otp.plugins.otp_totp.models import TOTPDevice
    from FISICARM.models import Capitulo, Experimento

    def exigir(ok, texto):
        if not ok:
            raise RuntimeError(texto)

    exigir(not settings.DEBUG and settings.SETTINGS_MODULE == "operacion_rm", "Perfil incorrecto.")
    exigir(get_connection().host == settings.EMAIL_HOST, "Backend de correo incorrecto.")
    # No crear usuarios ni enviar mensajes fuera de la aplicación.
    with transaction.atomic(), connection.cursor() as c:
        c.execute("SHOW transaction_read_only")
        exigir(c.fetchone() == ("off",), "Sin escritura.")
        c.execute("SET LOCAL lock_timeout='3s'")
        # Probar INSERT sin consumir una secuencia y retirar la fila de prueba al salir.
        c.execute("CREATE TEMP TABLE rm_ensayo_escritura (id integer) ON COMMIT DROP")
        c.execute("INSERT INTO rm_ensayo_escritura VALUES (1)")
        exigir(TOTPDevice.objects.filter(confirmed=True, user__is_staff=True, user__is_active=True).exists(),
               "Falta dispositivo OTP.")
        exigir(Capitulo.objects.count() == 16 and not Capitulo.objects.exclude(estado="borrador").exists()
               and not Experimento.objects.filter(publicado=True).exists(), "Estado editorial inesperado.")
        cliente = Client(HTTP_HOST="radiologymodels.com")
        exigir(cliente.get(reverse("admin:login"), secure=True).status_code == 200, "Acceso al panel.")
        transaction.set_rollback(True)
    # Solo se toca una carpeta aleatoria nueva. No sobrescribir archivos de la web.
    with TemporaryDirectory(dir=settings.MEDIA_ROOT, prefix="rm-verificacion-") as nombre:
        carpeta = Path(nombre)
        carpeta.chmod(0o2750)
        for sufijo in ("prueba.txt", "nueva/prueba.txt"):
            relativo = default_storage.save(carpeta.name + "/" + sufijo, ContentFile(b"rm"))
            p = settings.MEDIA_ROOT / relativo
            exigir(p.stat().st_gid == os.getegid() and stat.S_IMODE(p.stat().st_mode) == 0o640
                   and p.read_bytes() == b"rm" and p.parent.stat().st_mode & 0o050 == 0o050,
                   "Error de permisos.")
    print("Escritura temporal revertida, OTP configurado, acceso y permisos de subida verificados.")


if __name__ == "__main__":
    try:
        verificar()
    except Exception as error:
        import traceback
        print("Error de operación", type(error).__name__, traceback.extract_tb(error.__traceback__)[-1].lineno)
        sys.exit(1)
