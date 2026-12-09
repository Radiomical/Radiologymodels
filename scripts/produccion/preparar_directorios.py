"""Preparar directorios privados sin instalar ni activar la unidad de systemd."""
import json
import os
from pathlib import Path
import pwd
import re
import secrets
import socket
import stat
import subprocess
import sys

from dotenv import dotenv_values


def exigir(condicion, mensaje):
    if not condicion:
        raise RuntimeError(mensaje)


def carpeta(ruta):
    """No cambiar de propietario ni de permisos sobre directorios preexistentes."""
    ruta.mkdir(mode=0o700, exist_ok=True)
    info = ruta.lstat()
    exigir(stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid()
           and stat.S_IMODE(info.st_mode) == 0o700, "Directorio no privado o ajeno. Revisar la candidata.")


def leer_privado(ruta):
    info = ruta.lstat()
    exigir(stat.S_ISREG(info.st_mode) and info.st_uid == os.geteuid()
           and stat.S_IMODE(info.st_mode) == 0o600, "Permisos incorrectos en archivo de la candidata.")
    return ruta.read_text(encoding="utf-8")


def conservar(ruta, texto):
    """Escritura exclusiva e idempotente. Nunca reemplazar archivos distintos."""
    if not ruta.exists():
        with ruta.open("x", encoding="utf-8") as salida:
            salida.write(texto)
    exigir(leer_privado(ruta) == texto, "El fichero existente difiere. Se conserva sin modificar.")


def preparar(home, usuario, plantilla, alias, oficial, ip):
    os.umask(0o077)
    raiz = home / "webpage_nueva"
    exigir(raiz.is_dir() and raiz.resolve() == raiz, "Revisar el directorio de la candidata.")
    carpeta(raiz)
    exigir((home / "webpage/Media").is_dir() and not (home / "webpage/Media").is_symlink(),
           "Revisar la ruta pública de Media.")
    exigir((raiz / "entorno/bin/gunicorn").is_file(), "Falta el entorno de la fase 8.5.3.")
    exigir(leer_privado(raiz / "entorno-tls.conf").strip() == "SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt",
           "Revisar el archivo de certificados del entorno paralelo.")
    exigir(re.fullmatch(r"[a-z_][a-z0-9_-]*", usuario) and re.fullmatch(r"/[a-zA-Z0-9_/-]+", str(home)),
           "La ruta o el usuario necesitan revisión.")
    # Solo leer el .env utilizado por WSGI. No copiar los secretos de otros servicios.
    anterior = home / "webpage/Webb/secrets/.env"
    exigir(anterior.is_file() and anterior.resolve() == anterior, "Revisar la configuración anterior.")
    valores = dotenv_values(anterior, interpolate=False)
    exigir(valores.get("DB_HOST", "").lower().rstrip(".") == alias
           and valores.get("DB_PORT") in (None, "", "5432"), "El servidor o el puerto no coinciden.")
    for destino in (alias, oficial):
        direcciones = {x[4][0] for x in socket.getaddrinfo(destino, 5432, socket.AF_INET, socket.SOCK_STREAM)}
        exigir(direcciones == {ip}, "La resolución DNS privada ha cambiado.")
    conexion = {k: valores.get(k) for k in ("DB_NAME", "DB_USER", "DB_PASSWORD")}
    exigir(all(v and "$" + "{" not in v for v in conexion.values()), "Revisar la configuración PostgreSQL.")
    conexion["DB_HOST"] = oficial
    for nombre in ("privado", "preparacion", "codigo", "codigo/MediaPrivada", "codigo/.local",
                   "codigo/.local/transferencias", "codigo/.local/respaldos-articulos", "publico", "publico/static"):
        carpeta(raiz / nombre)
    archivo = raiz / "privado/conexion.json"
    # Una segunda ejecución conserva la clave independiente de las sesiones de la candidata.
    clave = json.loads(leer_privado(archivo))["SECRET_KEY"] if archivo.exists() else secrets.token_urlsafe(64)
    exigir(isinstance(clave, str) and len(clave) >= 50, "Clave de la candidata inválida.")
    conexion["SECRET_KEY"] = clave
    conservar(archivo, json.dumps(conexion, sort_keys=True) + "\n")
    unidad = raiz / "preparacion/gunicorn-rm.service"
    conservar(unidad, plantilla.replace("@HOME@", str(home)).replace("@USER@", usuario))
    return unidad


def estado():
    for servicio in ("nginx", "gunicorn"):
        subprocess.run(["systemctl", "is-active", "--quiet", servicio], check=True)
    return subprocess.check_output(["systemctl", "show", "nginx", "gunicorn", "-p", "MainPID", "--value"])


def main(parametros):
    home = Path.home()
    usuario = pwd.getpwuid(os.geteuid()).pw_name
    exigir(os.geteuid() and Path(sys.prefix) == home / "webpage_nueva/entorno",
           "Usar el intérprete nuevo como propietario de la web.")
    antes = estado()
    unidad = preparar(home, usuario, **parametros)
    print("Configuración privada y directorios verificados. Sin conexión a PostgreSQL.", flush=True)
    resultado = subprocess.run(["systemd-analyze", "--man=no", "verify", str(unidad)], capture_output=True)
    exigir(resultado.returncode == 0, "Revisar la unidad con systemd-analyze verify. No se ha instalado.")
    exigir(estado() == antes, "Revisar el estado de los servicios originales.")
    print("Unidad de Gunicorn validada sin instalar. Nginx y Gunicorn originales sin cambios.")


if __name__ == "__main__":
    try:
        # El lanzador proporciona la plantilla y los metadatos de Azure por la entrada SSH.
        main(PARAMETROS)
    except RuntimeError as error:
        sys.exit(str(error))
    except Exception as error:
        sys.exit("Preparación incompleta. Revisar la VM. Tipo de error: " + type(error).__name__)
