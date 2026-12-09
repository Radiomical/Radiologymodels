"""Ensayo de permisos en Docker. Solo usa tmpfs y una configuración inventada."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import shlex
import shutil
import stat
import subprocess as sp
import sys
from zipfile import ZipFile

from previa import exigir, servicio
from sitios import DOMINIO, sitio

HOME = Path("/home/ensayo")
RAIZ = HOME / "webpage_nueva"
CODIGO = RAIZ / "codigo"
MEDIA = HOME / "webpage/Media"
ESTATICOS = Path("/var/www/radiologymodels-rm/static")
SOCKET = Path("/run/gunicorn-rm/web.sock")
PRIVADA = CODIGO / "MediaPrivada"
RESPALDOS = CODIGO / ".local/respaldos-articulos"
CLAVES = RAIZ / "privado/conexion.json"
USUARIO, WWW = 1000, 33


def crear(ruta, uid, gid, modo):
    ruta.mkdir(parents=True, exist_ok=True)
    os.chown(ruta, uid, gid)
    ruta.chmod(modo)


def como(uid):
    return ["setpriv", "--reuid", str(uid), "--regid", str(WWW), "--clear-groups", "--no-new-privs"]


def aplicacion():
    """El trabajador escribe medios y respaldos, pero no puede alterar código ni estáticos."""
    import django
    django.setup()
    from django.conf import settings
    from django.core.files.base import ContentFile
    from django.core.files.storage import default_storage
    from django.core.management import call_command
    from django.urls import reverse
    from FISICARM.models import AlmacenBorradores

    exigir("default_transaction_read_only=on" in settings.DATABASES["default"]["OPTIONS"]["options"],
           "Se perdió la protección de PostgreSQL.")
    exigir(not os.access(CODIGO / "Webb/settings.py", os.W_OK) and not os.access(ESTATICOS, os.W_OK),
           "Código o estáticos públicos modificables por el trabajador.")
    call_command("collectstatic", verbosity=0, interactive=False)
    default_storage.save("nueva/publica.txt", ContentFile(b"publica"))
    AlmacenBorradores().save("figuras/privada.txt", ContentFile(b"borrador"))
    (RESPALDOS / "prueba").write_bytes(b"privado")
    print(reverse("admin:login"))


def comprobar_nginx():
    """Ejecutado con el UID de Nginx, sin privilegios suplementarios."""
    for ruta in (CLAVES, PRIVADA / "figuras/privada.txt", RESPALDOS / "prueba", CODIGO / "Webb/settings.py"):
        exigir(not os.access(ruta, os.R_OK), "Nginx tiene acceso a contenido privado.")
    for ruta in (MEDIA / "nueva/publica.txt", ESTATICOS / "radiologymodels-v1.js"):
        exigir(os.access(ruta, os.R_OK) and not os.access(ruta, os.W_OK)
               and not os.access(ruta.parent, os.W_OK), "Revisar permisos públicos.")
    exigir(os.access(SOCKET, os.W_OK) and not os.access(SOCKET.parent, os.W_OK), "Socket incorrecto.")


def probar():
    from ensayar_vm import HUELLA
    from retorno import consultar
    # Nunca ejecutar operaciones de propietario en el host ni en un volumen persistente.
    montajes = {l.split()[1]: l.split()[2] for l in Path("/proc/mounts").read_text().splitlines()}
    exigir(os.geteuid() == 0 and os.listdir("/sys/class/net") == ["lo"]
           and all(montajes.get(p) == "tmpfs" for p in ("/tmp", "/home", "/var/www", "/run")),
           "Solo se permite el contenedor aislado.")
    os.umask(0o022)
    crear(HOME, USUARIO, WWW, 0o710)
    crear(RAIZ, USUARIO, WWW, 0o700)
    crear(CODIGO, 0, WWW, 0o750)
    crear(MEDIA, USUARIO, WWW, 0o2750)
    crear(PRIVADA, USUARIO, WWW, 0o700)
    crear(RESPALDOS, USUARIO, WWW, 0o700)
    crear(CLAVES.parent, USUARIO, WWW, 0o700)
    crear(SOCKET.parent, USUARIO, WWW, 0o750)
    crear(RAIZ / "publico/static", USUARIO, WWW, 0o700)
    crear(ESTATICOS, 0, WWW, 0o750)
    paquete = Path("/lote/codigo.zip")
    actual = hashlib.sha256(paquete.read_bytes()).hexdigest()
    candidata = "db17282af1b36bde8100663104efc067a105725f034cd8722cdeae1e2b4bdf11"
    exigir(actual in (HUELLA, candidata), "ZIP no revisado.")
    with ZipFile(paquete) as z:
        z.extractall(CODIGO)
    if actual == HUELLA:
        shutil.copyfile("/perfil.py", CODIGO / "Webb/settings_archivos.py")
    CLAVES.write_text(json.dumps(dict(DB_HOST="prueba.postgres.database.azure.com", DB_NAME="prueba",
                                     DB_USER="local", DB_PASSWORD=secrets.token_hex(), SECRET_KEY=secrets.token_hex(40))))
    os.chown(CLAVES, USUARIO, WWW)
    CLAVES.chmod(0o600)
    texto = Path("/pruebas/archivos.conf.in").read_text().replace("@HOME@", str(HOME))
    permitidas = {Path(l.split("=", 1)[1]) for l in texto.splitlines() if l.startswith("ReadWritePaths=")}
    exigir(permitidas == {MEDIA, PRIVADA, RESPALDOS}, "Excepciones de escritura inesperadas.")
    env = dict(PATH="/usr/bin:/bin", PYTHONPATH=str(CODIGO), HOME=str(HOME), PYTHONDONTWRITEBYTECODE="1",
               DJANGO_SETTINGS_MODULE=texto.split("DJANGO_SETTINGS_MODULE=")[1].splitlines()[0])
    os.umask(0o077)
    login = sp.check_output(como(USUARIO) + [sys.executable, "-B", __file__, "app"],
                            cwd=CODIGO, env=env, text=True).strip()
    for p, modo in ((MEDIA / "nueva/publica.txt", 0o640), (PRIVADA / "figuras/privada.txt", 0o600),
                    (RESPALDOS / "prueba", 0o600)):
        exigir(stat.S_IMODE(p.stat().st_mode) == modo, "Modo de archivo incorrecto.")
    # El árbol de recopilación es privado. Solo la copia verificada de publicación se comparte.
    origen = RAIZ / "publico/static"
    total = 0
    for p in origen.rglob("*"):
        exigir(not p.is_symlink(), "Enlace inesperado.")
        destino = ESTATICOS / p.relative_to(origen)
        if p.is_dir():
            crear(destino, 0, WWW, 0o750)
        else:
            shutil.copyfile(p, destino)
            os.chown(destino, 0, WWW)
            destino.chmod(0o640)
            exigir(p.read_bytes() == destino.read_bytes(), "Copia distinta.")
            total += 1
    unidad = Path("/pruebas/gunicorn-rm.service").read_text()
    orden = shlex.split(unidad.split("ExecStart=")[1].splitlines()[0])
    orden[0] = "/opt/candidata/entorno/bin/gunicorn"
    with servicio(como(USUARIO) + orden, SOCKET, env, CODIGO):
        exigir(stat.S_IMODE(SOCKET.stat().st_mode) == 0o770, "Modo del socket incorrecto.")
        sp.run(como(WWW) + [sys.executable, "-B", __file__, "nginx"], check=True)
        probar_http(login, consultar)
    print(total, "estáticos cotejados. Socket, lectura pública, aislamiento privado y HTTPS correctos.")


def probar_http(login, consultar):
    tmp = Path("/tmp")
    sp.run(["openssl", "req", "-x509", "-nodes", "-newkey", "rsa:2048", "-days", "1",
            "-subj", "/CN=" + DOMINIO, "-addext", "subjectAltName=DNS:" + DOMINIO,
            "-keyout", "key.pem", "-out", "cert.pem"], cwd=tmp, stderr=sp.PIPE, check=True)
    virtual = sitio("nueva", "/admin/", prueba=True, operacion=True)
    virtual = virtual.replace("/tmp/static/", str(ESTATICOS) + "/").replace("/tmp/Media/", str(MEDIA) + "/")
    virtual = virtual.replace("/tmp/nueva.sock", str(SOCKET))
    (tmp / "nginx.conf").write_text("""
        daemon off;
        pid /tmp/nginx.pid;
        error_log stderr crit;
        events { worker_connections 128; }
        http {
            access_log off;
            include /etc/nginx/mime.types;
            client_body_temp_path /tmp/body;
            proxy_temp_path /tmp/proxy;
            fastcgi_temp_path /tmp/fastcgi;
            uwsgi_temp_path /tmp/uwsgi;
            scgi_temp_path /tmp/scgi;
        """ + virtual + "}")
    for nombre in ("cert.pem", "key.pem", "nginx.conf"):
        os.chown(tmp / nombre, WWW, WWW)
    orden = ["/opt/proxy/lib/ld-musl-x86_64.so.1", "--library-path", "/opt/proxy/lib:/opt/proxy/usr/lib",
             "/opt/proxy/nginx", "-p", "/tmp/", "-c", "/tmp/nginx.conf"]
    with servicio(como(WWW) + orden, tmp / "https.sock", {}, tmp):
        exigir(consultar(login)[0] == 200, "El proxy no conecta con Gunicorn.")
        exigir(consultar("/img/nueva/publica.txt")[2] == b"publica", "Medio inaccesible.")
        exigir(consultar("/static/radiologymodels-v1.js")[2] == (ESTATICOS / "radiologymodels-v1.js").read_bytes(),
               "Estático distinto.")
        exigir(consultar("/MediaPrivada/figuras/privada.txt")[0] == 404, "Figura expuesta.")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        probar()
    elif sys.argv[1] == "app":
        aplicacion()
    else:
        comprobar_nginx()
