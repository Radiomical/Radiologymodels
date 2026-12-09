"""Copia puntual por SSH. La contraseña solo la solicita el cliente OpenSSH."""

import argparse
import hashlib
import json
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile


# Python 3.8 de la VM recibe este programa por stdin. El ZIP sale por stdout
# directamente hacia Windows, sin crear ficheros ni ejecutar Django en la VM.
INVENTARIO = r'''
import hashlib, json, os, stat, sys, zipfile
from pathlib import Path

base = Path.cwd()
if not all((base / p).is_dir() for p in ("static", "Media", "Webb", "templates")):
    raise SystemExit("Faltan directorios del proyecto.")
medios = {"static", "Media", "MediaPrivada", "templates"}
omitidos = {"secrets", "__pycache__", "appprojectenv", "node_modules", "venv", "env"}
def error(exc):
    raise exc

def arboles():
    # Tras 8.10.2 solo se admite el enlace de compatibilidad a la raíz Media del usuario.
    # Mantener Media/... en el ZIP y rechazar enlaces dentro de ese árbol.
    enlace = base / "Media"
    separado = enlace.is_symlink()
    if separado:
        destino = Path.home() / "Media"
        if (base != Path.home() / "webpage" or enlace.resolve(strict=True) != destino
                or destino.is_symlink() or os.readlink(enlace) != str(destino)):
            raise RuntimeError("Destino de Media inesperado.")
    for carpeta, dirs, nombres in os.walk(base, onerror=error):
        if separado and Path(carpeta) == base:
            dirs.remove("Media")
        yield carpeta, dirs, nombres
    if separado:
        yield from os.walk(enlace, onerror=error)

def inventario():
    datos = {}
    for carpeta, dirs, nombres in arboles():
        raiz = Path(carpeta)
        dirs[:] = sorted(d for d in dirs if d not in omitidos and not d.startswith(".")
                         and not (raiz / d / "pyvenv.cfg").exists())
        if any((raiz / d).is_symlink() for d in dirs):
            raise RuntimeError("Revisar enlace de directorio antes de copiar.")
        for nombre in sorted(nombres):
            ruta = raiz / nombre
            relativa = ruta.relative_to(base)
            if nombre.startswith(".") or ruta.suffix.lower() in {".pem", ".key", ".pfx", ".p12", ".sqlite3", ".env", ".pyc"}:
                continue
            if (relativa.parts[0] not in medios and ruta.suffix.lower() not in {".py", ".html", ".css", ".js"}
                    and nombre != "referencias.json" and not nombre.startswith("requirements")):
                continue
            info = ruta.lstat()
            if not stat.S_ISREG(info.st_mode):
                raise RuntimeError("Revisar fichero especial o enlace antes de copiar.")
            datos[relativa.as_posix()] = (info.st_ino, info.st_size, info.st_mtime_ns)
    return datos

antes = inventario()
if not all(any(n.startswith(c + "/") for n in antes) for c in ("Media", "static")):
    raise RuntimeError("No hay archivos en Media o static.")
print("Origen:", len(antes), "archivos,", sum(x[1] for x in antes.values()) // 2**20, "MiB", file=sys.stderr)
huellas = {}
'''

REMOTO = INVENTARIO + r'''with zipfile.ZipFile(sys.stdout.buffer, "w", allowZip64=True) as z:
    for nombre in antes:
        h = hashlib.sha256()
        ruta = base / nombre
        info = zipfile.ZipInfo.from_file(str(ruta), nombre, strict_timestamps=False)
        with os.fdopen(os.open(ruta, os.O_RDONLY | os.O_NOFOLLOW), "rb") as f, z.open(info, "w", force_zip64=True) as destino:
            for bloque in iter(lambda: f.read(1024 * 1024), b""):
                h.update(bloque)
                destino.write(bloque)
        huellas[nombre] = h.hexdigest()
    if antes != inventario():
        raise RuntimeError("El origen cambió durante la lectura. Repetir sin editar.")
    z.writestr("SHA256.json", json.dumps(huellas, sort_keys=True))
'''


def verificar(archivo):
    """Comprobar el inventario completo sin extraer nombres procedentes del servidor."""
    grupos = Counter()
    with ZipFile(archivo) as copia:
        huellas = json.loads(copia.read("SHA256.json"))
        if sorted(copia.namelist()) != sorted([*huellas, "SHA256.json"]):
            raise ValueError("El inventario y los archivos no coinciden.")
        for nombre, esperada in huellas.items():
            with copia.open(nombre) as entrada:
                if hashlib.file_digest(entrada, "sha256").hexdigest() != esperada:
                    raise ValueError("Un archivo difiere del original.")
            grupo = nombre.split("/")[0]
            grupos[grupo if grupo in {"Media", "static", "MediaPrivada", "templates"} else "codigo"] += 1
        if not grupos["Media"] or not grupos["static"] or "manage.py" not in huellas:
            raise ValueError("Copia incompleta.")
    return dict(grupos)


def copiar(host, destino):
    # La carpeta es hermana del repositorio. Un intento fallido nunca sustituye una copia.
    if destino.resolve().is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Guardar la copia fuera de Git.")
    destino.mkdir(exist_ok=True)
    temporal = destino / "webpage.zip.parcial"
    final = destino / "webpage.zip"
    if final.exists() or temporal.exists():
        raise FileExistsError("Ya existe una copia o descarga parcial en esa carpeta.")
    orden = ["ssh", "-T", "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
             "-o", "ClearAllForwardings=yes", "-o", "ForwardAgent=no", "-o", "ConnectTimeout=20",
             "-o", "ServerAliveInterval=30", "--", host, "cd ~/webpage && python3 -B -"]
    print("Conectando. Si SSH pide contraseña, escríbela aquí aunque no aparezca en pantalla.", flush=True)
    with subprocess.Popen(orden, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as ssh:
        ssh.stdin.write(REMOTO.encode("utf-8"))
        ssh.stdin.close()
        try:
            primero = ssh.stdout.read(4)
            if primero != b"PK\x03\x04":
                raise RuntimeError("SSH no devolvió un ZIP válido. Comprueba el acceso.")
            with temporal.open("xb") as salida:
                salida.write(primero)
                for bloque in iter(lambda: ssh.stdout.read(1024 * 1024), b""):
                    salida.write(bloque)
                    if salida.tell() % (128 * 1024**2) < len(bloque):
                        print("Recibidos", salida.tell() // 2**20, "MiB", flush=True)
        finally:
            ssh.stdout.close()
        if ssh.wait() != 0:
            raise RuntimeError("Transferencia incompleta. No utilizar el archivo parcial.")
    print("Comprobando todos los archivos…", flush=True)
    grupos = verificar(temporal)
    informe = {"fecha": datetime.now().astimezone().isoformat(), "archivos": grupos,
               "bytes": temporal.stat().st_size}
    temporal.rename(final)
    (destino / "verificacion.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
    print("Copia verificada:", final, grupos)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host")
    parser.add_argument("destino", type=Path)
    opciones = parser.parse_args()
    copiar(opciones.host, opciones.destino)
