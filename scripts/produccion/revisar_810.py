"""Revisión sin escrituras. No mostrar peticiones, nombres de archivos ni secretos."""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess


def leer(*orden):
    return subprocess.check_output(orden, stdin=subprocess.DEVNULL, timeout=25, text=True)


def categoria(linea):
    for texto in ("permission denied", "no such file", "too large body", "upstream timed out",
                  "connect() failed", "prematurely closed", "too many open files", "ssl_do_handshake",
                  "client intended to send", "directory index", "invalid method", "broken pipe",
                  "connection reset", "conflicting server name", "no live upstreams"):
        if texto in linea.lower():
            return texto
    return "otra"


def huella(raiz):
    """Reproducir el inventario Media del ZIP sin exponer nombres ni cargar imágenes completas."""
    archivos = {}
    for ruta in raiz.rglob("*"):
        if ruta.is_symlink():
            raise RuntimeError("Enlace interno inesperado.")
        if ruta.is_file():
            digest = hashlib.sha256()
            with ruta.open("rb") as f:
                for bloque in iter(lambda: f.read(1024 * 1024), b""):
                    digest.update(bloque)
            archivos[ruta.relative_to(raiz).as_posix()] = digest.hexdigest()
    return len(archivos), hashlib.sha256(json.dumps(archivos, sort_keys=True).encode()).hexdigest()


def conexiones():
    """Un archivo de socket puede persistir sin que ningún proceso esté escuchando."""
    escuchas = leer("sudo", "-n", "ss", "-H", "-xl").splitlines()
    for ruta in ("/run/gunicorn.sock", "/run/gunicorn-rm/web.sock"):
        print(ruta, "archivo socket", Path(ruta).is_socket(),
              "escuchas", sum(ruta in l.split() for l in escuchas))
    for unidad in ("gunicorn", "gunicorn-rm"):
        print(unidad, "tiene proceso", leer("systemctl", "show", unidad, "-p", "MainPID", "--value").strip() != "0")


def revisar():
    home = Path.home()
    media = home / "webpage/Media"
    destino = home / "Media"
    if media.is_symlink():
        conexiones()
        if destino.is_symlink() or not destino.is_dir() or media.resolve(strict=True) != destino:
            raise RuntimeError("Revisar el destino del enlace de compatibilidad.")
        print("Enlace correcto. Archivos y SHA-256", *huella(destino))
        print("Socket anterior ausente", not os.path.lexists("/run/gunicorn.sock"),
              "nuevo presente", Path("/run/gunicorn-rm/web.sock").is_socket())
        rutas = leer("systemctl", "show", "gunicorn-rm", "-p", "ReadWritePaths", "--value").split()
        print("Escritura de systemd en Media nueva", str(destino) in rutas and str(media) not in rutas)
        print("Nginx válido", subprocess.run(["sudo", "-n", "/usr/sbin/nginx", "-t"],
              capture_output=True, timeout=20).returncode == 0)
    print("Media", media.is_symlink(), destino.exists(), destino.is_symlink(),
          media.stat().st_dev == home.stat().st_dev, "enlaces internos",
          sum(p.is_symlink() for p in media.rglob("*")), "archivos",
          sum(p.is_file() for p in media.rglob("*")))
    for nombre in ("gunicorn.socket", "gunicorn.service", "gunicorn-rm.service", "nginx.service"):
        print(nombre, leer("systemctl", "show", nombre, "-p", "ActiveState,UnitFileState,NRestarts").splitlines())
    for nombre in ("/etc/radiologymodels/nueva.conf", "/etc/radiologymodels/anterior.conf",
                   "/etc/systemd/system/gunicorn-rm.service.d/operacion.conf", "/opt/radiologymodels/operacion_rm.py"):
        texto = leer("sudo", "-n", "cat", nombre)
        print(Path(nombre).name, "rutas antigua/nueva", texto.count(str(media)), texto.count(str(destino)),
              "perfil original", "from Webb.settings_archivos import *" in texto)
    lineas = leer("sudo", "-n", "tail", "-n", "5000", "/var/log/nginx/error.log").splitlines()
    errores = Counter()
    for linea in lineas:
        if linea[:19] >= "2026/12/09 18:57:21" and re.match(r"^\d{4}/\d\d/\d\d .*?\[(error|crit|alert|emerg)\]", linea):
            grupo = next((p for p in ("/img/", "/static/", "/fisica-rm/", "/run/gunicorn.sock",
                                       "/run/gunicorn-rm/web.sock", "/webpage/Media/", "/Media/",
                                       "/favicon.ico", "/robots.txt", "/.well-known/") if p in linea), "otra")
            if "no such file" in linea.lower():
                tipo = next((x for x in ("connect()", "open()", "openat()", "stat()", "unlink()",
                                          "access()", "readlink()", "execve()") if x in linea), "otro")
                print("Archivo ausente", linea[:19], tipo, grupo, "petición HTTP", "request:" in linea,
                      "upstream", "upstream:" in linea)
            errores[(linea[:19], categoria(linea), grupo)] += 1
    print("Nginx", sum(errores.values()), errores.most_common(5))


if __name__ == "__main__":
    revisar()
