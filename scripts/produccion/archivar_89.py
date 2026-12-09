"""Codificar la instalación y los medios privados en memoria, sin escribir en la VM."""
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path
import stat
import subprocess as sp
import sys
from zipfile import ZipFile, ZIP_DEFLATED

CODIGO = "codigo-6f09ee4"


def inventario(raiz):
    archivos = {}
    for carpeta in (CODIGO, "publico/static"):
        base = raiz / carpeta
        if not base.is_dir() or base.resolve() != base:
            raise RuntimeError("Directorio inesperado.")
        for p in base.rglob("*"):
            if p.is_symlink() or p.stat().st_uid != os.getuid():
                raise RuntimeError("Enlace o propietario incorrecto.")
            if p.is_dir():
                continue
            info = p.stat()
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise RuntimeError("Archivo no ordinario.")
            archivos[p.relative_to(raiz).as_posix()] = (info.st_size, info.st_mtime_ns, info.st_ino)
    return archivos


def paquete(raiz):
    previo = inventario(raiz)
    if sum(t[0] for t in previo.values()) > 512 * 1024**2:
        raise RuntimeError("Revisar el tamaño antes de empaquetar.")
    huellas = {}
    salida = BytesIO()
    with ZipFile(salida, "w", compression=ZIP_DEFLATED, compresslevel=2) as z:
        for nombre in sorted(previo):
            with os.fdopen(os.open(raiz / nombre, os.O_RDONLY | os.O_NOFOLLOW), "rb") as f:
                contenido = f.read()
            huellas[nombre] = hashlib.sha256(contenido).hexdigest()
            z.writestr(nombre, contenido)
        if previo != inventario(raiz):
            raise RuntimeError("Se modificó el contenido durante la lectura.")
        z.writestr("SHA256.json", json.dumps(huellas, sort_keys=True))
    return salida.getvalue(), huellas


if __name__ == "__main__":
    if os.getuid() == 0 or sys.stdout.isatty() or Path.cwd() != Path.home() / "webpage_nueva":
        sys.exit("Canal privado requerido.")
    datos, huellas = paquete(Path.cwd())
    # Comparar como Nginx el directorio publicado y la copia privada de collectstatic.
    sonda = """
import json, hashlib
from pathlib import Path
raiz = Path('/var/www/radiologymodels-rm/static')
print(json.dumps({p.relative_to(raiz).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in raiz.rglob('*') if p.is_file() and not p.is_symlink()}))
"""
    reales = sp.check_output(["sudo", "-n", "-u", "www-data", "/usr/bin/python3", "-I", "-B", "-c", sonda])
    if json.loads(reales) != {n[15:]: h for n, h in huellas.items() if n.startswith("publico/static/")}:
        sys.exit("Los estáticos publicados difieren.")
    sys.stdout.buffer.write(datos)
