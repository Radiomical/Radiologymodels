"""Preparación privada de 8.7.5. El lanzador proporciona DATOS por la entrada SSH."""
import fcntl
import json
import os
from pathlib import Path
import secrets
import shutil
import stat
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from types import ModuleType


def exigir(ok, motivo):
    if not ok:
        raise RuntimeError(motivo)


def escribir(carpeta, contenidos):
    for nombre, texto in contenidos.items():
        ruta = carpeta / nombre
        exigir(ruta.is_relative_to(carpeta) and ".." not in ruta.parts, "Ruta incorrecta.")
        ruta.parent.mkdir(parents=True, exist_ok=True)
        with ruta.open("xb") as archivo:
            archivo.write(texto.encode())


def comprobar_perfil(codigo):
    # Cargar las opciones reales sin abrir una conexión ni mostrar su contenido.
    prueba = """
import sys
def bloquear(evento, args):
    if evento in ('socket.connect', 'socket.getaddrinfo'):
        raise PermissionError
sys.addaudithook(bloquear)
import django
django.setup()
from django.conf import settings
from django.db import connection
from django.db.migrations.loader import MigrationLoader
disco = MigrationLoader(None).disk_migrations
if (sum(m.endswith('_origen_postgresql') for a,m in disco) != 8
    or connection.connection is not None or settings.DEBUG
    or 'default_transaction_read_only=on' not in connection.settings_dict['OPTIONS']['options']
    or settings.FILE_UPLOAD_PERMISSIONS != 0o600):
    raise RuntimeError
"""
    resultado = sp.run([sys.executable, "-B", "-c", prueba], cwd=codigo, capture_output=True,
                       env=dict(PATH="/usr/bin:/bin", DJANGO_SETTINGS_MODULE="Webb.settings_archivos"))
    exigir(not resultado.returncode, "Revisar el perfil privado de Django.")


def verificar_servicios(tmp, control):
    unidad = control / "gunicorn-rm.service"
    combinada = tmp / unidad.name
    combinada.write_bytes(unidad.read_bytes() + b"\n" + (control / "operacion/archivos.conf").read_bytes())
    for ruta in (unidad, combinada):
        sp.run(["systemd-analyze", "--man=no", "verify", str(ruta)], check=True, capture_output=True)
    # La sintaxis se comprueba sin privilegios, con certificados y sockets de prueba.
    sp.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
            "-subj", "/CN=localhost", "-keyout", "key.pem", "-out", "cert.pem"],
           cwd=tmp, capture_output=True, check=True)
    for ruta in ("anterior.conf", "nueva.conf", "operacion/nueva.conf"):
        sitio = (control / ruta).read_text()
        sitio = sitio.replace("listen 443", f"listen unix:{tmp}/s.sock").replace("listen 80;", f"listen unix:{tmp}/h.sock;")
        sitio = sitio.replace("/etc/letsencrypt/live/radiologymodels.com/fullchain.pem", str(tmp / "cert.pem"))
        sitio = sitio.replace("/etc/letsencrypt/live/radiologymodels.com/privkey.pem", str(tmp / "key.pem"))
        sitio = sitio.replace("include /etc/letsencrypt/options-ssl-nginx.conf;", "ssl_protocols TLSv1.2 TLSv1.3;")
        sitio = sitio.replace("ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;", "")
        temporales = "".join(f"{n}_temp_path {tmp}/{n};\n" for n in ("client_body", "proxy", "fastcgi", "uwsgi", "scgi"))
        conf = tmp / "prueba.conf"
        conf.write_text(f"pid {tmp}/pid; error_log stderr; events {{}} http {{ access_log off;\n"
                        + temporales + sitio + "\n}\n")
        prueba = sp.run(["/usr/sbin/nginx", "-t", "-p", str(tmp) + "/", "-c", str(conf)], capture_output=True)
        exigir(not prueba.returncode, "Revisar la sintaxis aislada de " + ruta)
    print("Unidad base y combinada, tres perfiles Nginx con TLS temporal verificados.")


def permisos(raiz, codigo):
    media = raiz.parent / "webpage/Media"
    exigir(media.resolve() == media and media.is_dir() and os.access(media, os.W_OK | os.X_OK),
           "Revisar Media y su propietario.")
    print("Media con grupo www-data y setgid:", media.group() == "www-data" and bool(media.stat().st_mode & stat.S_ISGID))
    # Solo lectura como el usuario de Nginx. No seguir enlaces ni imprimir nombres de medios.
    consulta = """
import os, sys, json
from pathlib import Path
media, codigo = map(Path, sys.argv[1:])
total = errores = modificables = 0
def fallo(error):
    raise error
for raiz, dirs, archivos in os.walk(media, onerror=fallo):
    modificables += os.access(raiz, os.W_OK)
    for nombre in dirs + archivos:
        p = Path(raiz) / nombre
        errores += p.is_symlink() or not os.access(p, os.R_OK)
    for nombre in archivos:
        total += 1
        modificables += os.access(Path(raiz) / nombre, os.W_OK)
privados = [codigo, codigo / 'MediaPrivada', codigo.parent / 'privado/conexion.json']
print(json.dumps(dict(medios=total, incidencias=errores, modificables=modificables,
                      privados_ocultos=all(not os.access(p, os.R_OK) for p in privados),
                      socket_actual=os.access('/run/gunicorn.sock', os.W_OK))))
"""
    r = sp.run(["sudo", "-n", "-u", "www-data", "--", "/usr/bin/python3", "-I", "-B", "-c",
                consulta, str(media), str(codigo)], capture_output=True)
    if r.returncode:
        print("Pendiente comprobar acceso de www-data. No se cambiaron permisos.")
    else:
        print("Acceso www-data:", json.loads(r.stdout))


def preparar(raiz, datos, docker=False):
    manifiesto, nuevos, controles, auxiliares = datos
    version = manifiesto["revision"][:7]
    exigir(version == "6f09ee4" and set(nuevos) == set(manifiesto["nuevos"]), "Revisar versión.")
    previa = ModuleType("previa")
    exec(compile(auxiliares["previa.py"], "previa.py", "exec"), vars(previa))
    os.umask(0o077)
    origen = raiz / "codigo"
    codigo = raiz / ("codigo-" + version)
    control = raiz / "preparacion" / version
    for p in (raiz, origen, control.parent, raiz / "publico", raiz / "publico/static", raiz / "privado"):
        previa.privada(p)
    if not docker:
        exigir(os.geteuid() and Path(sys.prefix) == raiz / "entorno"
               and raiz.parent == Path("/home") / manifiesto["usuario"], "Entorno incorrecto.")
        originales = previa.estado()
    archivos = {Path(n): bytes.fromhex(h) for n, h in manifiesto["archivos"].items()}
    base = {n: h for n, h in archivos.items() if n.as_posix() not in nuevos}
    gestion = {Path(n): bytes.fromhex(h) for n, h in manifiesto["control"].items()}
    with os.fdopen(os.open(raiz / ".ensayo.lock", os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600), "w") as bloqueo:
        fcntl.flock(bloqueo, fcntl.LOCK_EX | fcntl.LOCK_NB)
        exigir(not os.path.lexists(raiz / "previa.sock"), "Hay una vista previa pendiente.")
        exigir(len(base) == 1572 and previa.inventario(origen) == base, "La instalación de 8.6 difiere.")
        with TemporaryDirectory(dir=raiz) as nombre:
            tmp = Path(nombre)
            candidato = tmp / "codigo"
            shutil.copytree(origen, candidato)
            escribir(candidato, nuevos)
            escribir(tmp / "control", controles)
            arboles = [(candidato, codigo, archivos), (tmp / "control", control, gestion)]
            for fuente, destino, esperado in arboles:
                exigir(previa.inventario(fuente) == esperado, "El lote recibido difiere.")
                if os.path.lexists(destino):
                    previa.privada(destino)
                    exigir(previa.inventario(destino) == esperado, "El destino contiene cambios.")
            escribir(tmp, {n: auxiliares[n] for n in ("ajustes_previa.py", "datos_previa.py")})
            entorno = dict(PATH="/usr/bin:/bin", HOME=nombre, TMPDIR=nombre, PYTHONDONTWRITEBYTECODE="1",
                           PYTHONPATH=nombre + ":" + str(candidato), DJANGO_SETTINGS_MODULE="ajustes_previa",
                           CLAVE_PREVIA=secrets.token_urlsafe(64), RECURSOS_PREVIA=str(tmp / "static"))
            sp.run([sys.executable, "-B", str(tmp / "datos_previa.py")], env=entorno, cwd=candidato, check=True)
            estaticos = previa.inventario(tmp / "static")
            exigir(len(estaticos) == 1442 and estaticos == previa.inventario(raiz / "publico/static"),
                   "Revisar los estáticos de 8.6.")
            if not docker:
                verificar_servicios(tmp, tmp / "control")
            for fuente, destino, esperado in arboles:
                if not os.path.lexists(destino):
                    fuente.rename(destino)
                exigir(previa.inventario(destino) == esperado, "Revisar árbol final.")
            for n in ("MediaPrivada", ".local", ".local/transferencias", ".local/respaldos-articulos"):
                previa.privada(codigo / n)
            comprobar_perfil(codigo)
            print("Candidata privada verificada.", len(archivos), "archivos y", len(estaticos), "estáticos.")
            if not docker:
                permisos(raiz, codigo)
                exigir(previa.estado() == originales, "Cambió un proceso original.")
                print("Nginx y Gunicorn originales sin cambios.")


if __name__ == "__main__":
    preparar(Path.home() / "webpage_nueva", DATOS)
