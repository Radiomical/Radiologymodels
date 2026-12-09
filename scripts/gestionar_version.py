"""Conmutación reversible de Nginx en Linux. Sin argumentos solo comprueba la web."""
import argparse
import fcntl
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time

BASE = Path("/etc/radiologymodels")
ENLACE = Path("/etc/nginx/sites-enabled/radiologymodels")
SERVICIOS = {"anterior": "gunicorn.service", "nueva": "gunicorn-rm.service"}


def ejecutar(*orden):
    """No pasar por un intérprete ni heredar opciones de proxy del operador."""
    return subprocess.run(orden, check=True, timeout=20, stdout=subprocess.PIPE,
                          env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin"}).stdout


def validar():
    """Aceptar solo los dos sitios instalados por el administrador en la fase de preparación."""
    for ruta in (BASE, ENLACE.parent, BASE / "dominio", *(BASE / (v + ".conf") for v in SERVICIOS)):
        info = ruta.lstat()
        if info.st_uid or info.st_mode & 0o022 or ruta.is_symlink():
            raise ValueError("Propiedad o permisos inseguros en " + str(ruta))
        if ruta not in (BASE, ENLACE.parent) and not stat.S_ISREG(info.st_mode):
            raise ValueError("Se esperaba un archivo normal.")
    dominio = (BASE / "dominio").read_text().strip()
    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,251}[a-z0-9]", dominio):
        raise ValueError("Dominio no válido.")
    if not ENLACE.is_symlink() or ENLACE.lstat().st_uid:
        raise ValueError("Falta el enlace administrado por root.")
    for version in SERVICIOS:
        if ENLACE.resolve(strict=True) == BASE / (version + ".conf"):
            return version, dominio
    raise ValueError("El sitio activo no pertenece a esta instalación.")


def comprobar(version, dominio):
    """Consultar el Nginx local por HTTPS con SNI, certificado y versión verificables."""
    ejecutar("systemctl", "is-active", "--quiet", SERVICIOS[version])
    for intento in range(5):
        try:
            for recurso in ("/", "/static/radiologymodels-v1.js"):
                respuesta = ejecutar("curl", "-q", "--silent", "--show-error", "--max-time", "5",
                                     "--resolve", dominio + ":443:127.0.0.1", "--output", "/dev/null",
                                     "--dump-header", "-", "https://" + dominio + recurso)
                cabeceras = respuesta.decode("latin1").lower().splitlines()
                marcas = [c.split(":", 1)[1].strip() for c in cabeceras if c.startswith("x-rm-version:")]
                if not cabeceras or cabeceras[0].split()[1:2] != ["200"] or marcas != [version]:
                    raise ValueError("Estado HTTP o marca de versión incorrectos en " + recurso)
            return
        except (ValueError, subprocess.SubprocessError):
            if intento == 4:
                raise
            time.sleep(1)  # Los procesos de Nginx pueden tardar en recoger la recarga.


def enlazar(version):
    """El enlace temporal queda fuera del comodín sites-enabled/* de Nginx."""
    temporal = ENLACE.with_name(".rm-" + str(os.getpid()))
    temporal.symlink_to(BASE / (version + ".conf"))
    try:
        os.replace(temporal, ENLACE)
    finally:
        temporal.unlink(missing_ok=True)


def recargar(version, dominio):
    ejecutar("nginx", "-t")
    ejecutar("systemctl", "reload", "nginx")
    comprobar(version, dominio)


def gestionar(destino):
    """Cambiar solo el tráfico. Nunca modificar tablas, ficheros de usuario ni servicios Gunicorn."""
    origen, dominio = validar()
    # Si el fichero nuevo está roto, validar el anterior tras recuperar el enlace.
    if destino != "anterior" or origen == destino:
        ejecutar("nginx", "-t")
    print("Configuración seleccionada:", origen, flush=True)
    if not destino or destino == origen:
        comprobar(origen, dominio)
        return
    # Una avería en la versión nueva no debe impedir el retorno a la antigua.
    if destino == "nueva":
        comprobar(origen, dominio)
    ejecutar("systemctl", "is-active", "--quiet", SERVICIOS[destino])
    try:
        enlazar(destino)
        recargar(destino, dominio)
    except BaseException:
        # Si la nueva falla revertimos el enlace. En una emergencia nunca reenviar
        # tráfico por iniciativa propia a la versión que se intenta retirar.
        if destino == "nueva":
            enlazar(origen)
            recargar(origen, dominio)
            print("Se ha verificado la vuelta a la versión anterior.", file=sys.stderr)
        else:
            print("Retorno sin verificar. Revisar Nginx y Gunicorn manualmente.", file=sys.stderr)
        raise
    print("Versión comprobada:", destino)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", nargs="?", choices=("verificar", "activar", "restaurar"), default="verificar")
    parser.add_argument("--confirmo-compatibilidad", action="store_true",
                        help="Se han validado las dos versiones con los datos y medios actuales.")
    args = parser.parse_args()
    if args.accion != "verificar" and not args.confirmo_compatibilidad:
        parser.error("Se requiere --confirmo-compatibilidad para cambiar el tráfico.")
    if os.geteuid() != 0:
        parser.error("Ejecutar la copia instalada por root en el servidor preparado.")
    # El descriptor del directorio serializa tanto la activación como la vuelta atrás.
    descriptor = os.open(BASE, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        gestionar({"activar": "nueva", "restaurar": "anterior"}.get(args.accion))
    finally:
        os.close(descriptor)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit("Operación sin completar. Verificar el sitio y el servicio activo. " + str(error))
