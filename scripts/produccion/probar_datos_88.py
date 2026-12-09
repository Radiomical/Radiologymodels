"""Probar la operación exacta sobre PostgreSQL desechable y el ZIP revisado."""
import os
from pathlib import Path
import sys
from zipfile import ZipFile

import django
import migraciones as m


def probar():
    os.umask(0o077)
    m.exigir(os.listdir("/sys/class/net") == ["lo"] and not Path("/tmp/pgdata").exists(), "Solo Docker.")
    with ZipFile("/lote/codigo.zip") as z:
        z.extractall(m.RAIZ)
    os.chdir(m.RAIZ)
    sys.path.insert(0, str(m.RAIZ))
    os.environ.update(CLAVE_PREVIA="x" * 60, RECURSOS_PREVIA="/tmp/static",
                      DJANGO_SETTINGS_MODULE="ajustes_previa", PGHOST="/tmp", PGDATA="/tmp/pgdata")
    import ajustes_previa as ajustes
    ajustes.DATABASES = {"default": dict(ENGINE="django.db.backends.postgresql", NAME="ensayo",
                                         HOST="/tmp", USER="postgres", PORT="5432")}
    django.setup()
    import datos_88
    m.ejecutar("initdb", "-D", "/tmp/pgdata", "-A", "trust", "--encoding=UTF8", "--no-locale")
    m.ejecutar("pg_ctl", "-D", "/tmp/pgdata", "-l", "/tmp/pg.log", "-o", "-c listen_addresses='' -k /tmp", "-w", "start")
    try:
        m.ejecutar("createdb", "ensayo")
        m.verificar_destino()
        volcado = m.sintetica()
        m.ejecutar("pg_restore", "--single-transaction", "--exit-on-error", "--no-owner", "--no-acl",
                   "-d", "ensayo", datos=volcado)
        ruta = m.RAIZ / "fisica.zip"
        ruta.write_bytes(sys.stdin.buffer.read())
        datos_88.migrar_importar(ruta, real=False)
    # Repetir la verificación de reapertura sobre la misma base efímera.
        from django.contrib.auth import get_user_model
        from django_otp.plugins.otp_totp.models import TOTPDevice
        import secrets, json
        cuenta = get_user_model().objects.create_superuser(username=secrets.token_hex(), password=secrets.token_hex())
        TOTPDevice.objects.create(user=cuenta, name="Temporal")
        clave = Path("/tmp/privado")
        clave.mkdir()
        (clave / "conexion.json").write_text(json.dumps(dict(DB_HOST="prueba.postgres.database.azure.com",
            SECRET_KEY=secrets.token_hex(40), DB_NAME="prueba", DB_USER="local", DB_PASSWORD=secrets.token_hex())))
        (clave / "correo.json").write_text(json.dumps(dict(EMAIL_BACKEND="django.core.mail.backends.smtp.EmailBackend",
            EMAIL_HOST="smtp.invalid", EMAIL_PORT=587, EMAIL_HOST_USER="prueba", EMAIL_HOST_PASSWORD="prueba",
            EMAIL_USE_TLS=True, EMAIL_USE_SSL=False, DEFAULT_FROM_EMAIL="a@example.org", SERVER_EMAIL="b@example.org")))
        Path("/tmp/Media").mkdir(exist_ok=True)
        import subprocess
        prueba = """import operacion_rm as o
o.DATABASES={'default':dict(ENGINE='django.db.backends.postgresql', NAME='ensayo', HOST='/tmp', USER='postgres', PORT='5432')}
from pathlib import Path
o.MEDIA_ROOT=Path('/tmp/Media')
from comprobar_operacion import verificar
verificar()
"""
        subprocess.run([sys.executable, "-B", "-c", prueba], env=dict(os.environ,
            DJANGO_SETTINGS_MODULE="operacion_rm", PYTHONPATH="/pruebas:/tmp/web"), check=True)
    finally:
        m.ejecutar("pg_ctl", "-D", "/tmp/pgdata", "-m", "fast", "-w", "stop")


if __name__ == "__main__":
    probar()
