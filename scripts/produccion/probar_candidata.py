"""Prueba del ZIP candidato en un contenedor sin red. No usar secretos ni datos reales."""
import hashlib
import os
from pathlib import Path
import shlex
import socket
import stat
import subprocess
import sys
import time
from unittest.mock import patch
from zipfile import ZipFile

from preparar_directorios import preparar


def probar():
    home = Path("/tmp/operador")
    raiz = home / "webpage_nueva"
    codigo = raiz / "codigo"
    os.umask(0o077)
    for nombre in ("webpage/Media", "webpage/Webb/secrets", "webpage_nueva/entorno/bin"):
        (home / nombre).mkdir(parents=True)
    (raiz / "entorno/bin/gunicorn").symlink_to("/opt/candidata/entorno/bin/gunicorn")
    (raiz / "entorno-tls.conf").write_text("SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt\n")
    alias = "registro.prueba.private.postgres.database.azure.com"
    oficial = "prueba.postgres.database.azure.com"
    ip = "10.1.1.5"
    anterior = home / "webpage/Webb/secrets/.env"
    anterior.write_text(f"DB_HOST={alias}\nDB_NAME=ensayo\nDB_USER=ejemplo\nDB_PASSWORD=sintetica\n")
    plantilla = Path("/pruebas/gunicorn-rm.service").read_text()
    argumentos = (home, "operador", plantilla, alias, oficial, ip)
    with patch("socket.getaddrinfo", return_value=[(0, 0, 0, "", (ip, 5432))]):
        unidad = preparar(*argumentos)
        archivo = raiz / "privado/conexion.json"
        original = archivo.read_bytes()
        preparar(*argumentos)
        assert archivo.read_bytes() == original and stat.S_IMODE(archivo.stat().st_mode) == 0o600
        try:
            preparar(*argumentos[:-1], "10.1.1.6")
        except RuntimeError:
            pass
        else:
            raise AssertionError("El preparador aceptó un destino distinto.")
    paquete = Path("/lote/codigo.zip")
    assert hashlib.sha256(paquete.read_bytes()).hexdigest() == Path("/lote/SHA256.txt").read_text().split()[0]
    with ZipFile(paquete) as z:
        assert all(not n.startswith(("scripts/", "Media/", "MediaPrivada/", ".local/")) for n in z.namelist())
        assert not any(n.endswith((".env", ".sqlite3", ".pem", ".key", ".rmenc")) for n in z.namelist())
        z.extractall(codigo)
    os.chdir(codigo)
    sys.path.insert(0, str(codigo))
    os.environ["DJANGO_SETTINGS_MODULE"] = "Webb.settings_produccion"

    def rechazar(motivo):
        r = subprocess.run([sys.executable, "-B", "manage.py", "check"], capture_output=True)
        assert r.returncode and motivo in r.stderr.decode(), "La configuración insegura no se rechazó."

    archivo.chmod(0o644)
    rechazar("permisos")
    archivo.chmod(0o600)
    privada = codigo / "MediaPrivada"
    privada.rmdir()
    privada.symlink_to(home / "webpage/Media")
    rechazar("Solapamiento")
    privada.unlink()
    privada.mkdir()
    import django
    django.setup()
    from django.apps import apps
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection
    from django.db.migrations.loader import MigrationLoader
    from django.urls import reverse
    from ckeditor.fields import RichTextField
    from django.db.models import TextField
    from FISICARM.forms import editor, EditorTiptap
    from FISICARM.models import AlmacenBorradores
    from FISICARM.transferencia.exportador import carpeta_privada
    from Webb.respaldos import carpeta
    assert settings.DEBUG is False and settings.FISICARM_TIPTAP_LOCAL and settings.TC_TIPTAP_LOCAL
    assert len(settings.APPS_TIPTAP) == 8 and "ckeditor" not in settings.INSTALLED_APPS
    assert isinstance(editor("texto"), EditorTiptap)
    assert issubclass(RichTextField, TextField)
    assert Path(AlmacenBorradores().location) == privada
    assert carpeta_privada() == codigo / ".local/transferencias"
    assert carpeta() == codigo / ".local/respaldos-articulos"
    assert settings.DATABASES["default"]["OPTIONS"]["sslmode"] == "verify-full"
    assert "default_transaction_read_only=on" in settings.DATABASES["default"]["OPTIONS"]["options"]
    assert settings.EMAIL_BACKEND.endswith(".dummy.EmailBackend")
    assert not connection.connection
    migraciones = MigrationLoader(None).disk_migrations
    assert any(app == "FISICARM" for app, nombre in migraciones)
    call_command("check", deploy=True)
    call_command("collectstatic", interactive=False, verbosity=0)
    assert (settings.STATIC_ROOT / "fisicarm/editor/tiptap.min.js").is_file()
    assert not list(settings.STATIC_ROOT.rglob("*ckeditor*"))
    assert settings.STATIC_ROOT != settings.STATICFILES_DIRS[0]
    assert not connection.connection
    print("Aplicaciones:", len(apps.get_app_configs()), "Migraciones leídas sin base:", len(migraciones))
    # Misma orden de la unidad, salvo el socket de la prueba temporal.
    ruta = "/tmp/candidata.sock"
    linea = next(l for l in unidad.read_text().splitlines() if l.startswith("ExecStart="))
    argumentos = shlex.split(linea.split("=", 1)[1].replace("/run/gunicorn-rm/web.sock", ruta))
    proceso = subprocess.Popen(argumentos)
    try:
        for intento in range(100):
            if proceso.poll() is not None:
                raise RuntimeError("Gunicorn no arrancó.")
            if Path(ruta).is_socket():
                break
            time.sleep(0.1)
        assert stat.S_IMODE(Path(ruta).stat().st_mode) == 0o770
        def solicitar(host, https):
            with socket.socket(socket.AF_UNIX) as s:
                s.settimeout(15)
                s.connect(ruta)
                cabecera = "X-Forwarded-Proto: https\r\n" if https else ""
                s.sendall((f"GET {reverse('admin:login')} HTTP/1.1\r\nHost: {host}\r\n"
                           f"{cabecera}Connection: close\r\n\r\n").encode())
                return int(s.recv(4096).split()[1])
        assert solicitar("radiologymodels.com", False) == 301
        assert solicitar("radiologymodels.com", True) == 200
        assert solicitar("ajeno.invalid", True) == 400
        print("Socket privado, redirección, acceso al formulario y rechazo de Host ajeno comprobados.")
    finally:
        proceso.terminate()
        proceso.wait(timeout=20)


if __name__ == "__main__":
    probar()
