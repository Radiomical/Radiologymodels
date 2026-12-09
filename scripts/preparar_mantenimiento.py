"""8.7.5 · Empaquetar la revisión 38 y preparar la VM sin activar el sitio."""
import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess as sp
import sys
import secrets
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

from scripts.ensayar_vm import cargar, SCRIPTS

RAIZ = SCRIPTS.parent
REVISION = "6f09ee488941947c336d352a8bb206686a2f66b1"
VERSION = REVISION[:7]
LOTE = RAIZ / ".local" / ("candidato875-" + VERSION)


def git(*args):
    return sp.check_output(["git", *args], cwd=RAIZ)


def fuente(nombre):
    return git("show", REVISION + ":" + nombre)


def huella(datos):
    return hashlib.sha256(datos).hexdigest()


def construir(usuario, destino):
    """Conservar el diseño v1 y cada byte de los archivos que pasaron la prueba privada."""
    cambios = git("diff", "--name-only", REVISION + "^", REVISION).decode().splitlines()
    nuevos = [n for n in cambios if re.fullmatch(r"[a-zA-Z]+/migrations/\d{4}_origen_postgresql\.py", n)]
    if len(nuevos) != 8:
        raise RuntimeError("Revisar las migraciones de la revisión 38.")
    nuevos += ["Webb/migracion_origen_v1.py", "Webb/settings_archivos.py"]
    base = cargar()
    paquete = destino / "codigo.zip"
    paquete.write_bytes(base)
    with ZipFile(paquete, "a") as z:
        if set(nuevos).intersection(z.namelist()):
            raise RuntimeError("Colisión con la versión anterior.")
        for nombre in nuevos:
            # Hora fija y sin recompresión para reproducir el mismo SHA-256 en Windows.
            z.writestr(ZipInfo(nombre), fuente(nombre))
    with ZipFile(BytesIO(base)) as anterior, ZipFile(paquete) as z:
        if len(set(z.namelist())) != 1582 or len(z.namelist()) != 1582 or z.testzip():
            raise RuntimeError("Revisar la estructura del paquete.")
        if any(z.read(n) != anterior.read(n) for n in anterior.namelist()):
            raise RuntimeError("El contenido de 8.6 ha cambiado.")
        archivos = {n: huella(z.read(n)) for n in z.namelist()}
    if huella(paquete.read_bytes()) != "db17282af1b36bde8100663104efc067a105725f034cd8722cdeae1e2b4bdf11":
        raise RuntimeError("El ZIP reconstruido difiere del ensayado en la VM.")
    control = destino / "control"
    for nombre in ("sitios.py", "sitio.conf.in", "archivos.conf.in"):
        ruta = "scripts/produccion/" + nombre
        if (RAIZ / ruta).read_bytes().replace(b"\r\n", b"\n") != fuente(ruta):
            raise RuntimeError("La plantilla difiere de la revisión publicada.")
    temporal = RAIZ / ".local" / ("sitios875-" + secrets.token_hex(8))
    sp.run([sys.executable, "-B", "scripts/produccion/sitios.py", str(temporal), "--usuario", usuario],
           cwd=RAIZ, check=True)
    temporal.rename(control)
    unidad = fuente("scripts/produccion/gunicorn-rm.service").decode()
    unidad = unidad.replace("@HOME@", "/home/" + usuario).replace("@USER@", usuario)
    (control / "gunicorn-rm.service").write_bytes(unidad.encode())
    for ruta in (control / "gunicorn-rm.service", control / "operacion/archivos.conf"):
        ruta.write_bytes(ruta.read_bytes().replace(b"/webpage_nueva/codigo", b"/webpage_nueva/codigo-" + VERSION.encode()))
    (control / "gestionar_version.py").write_bytes(fuente("scripts/gestionar_version.py"))
    resumen = dict(revision=REVISION, usuario=usuario, zip=huella(paquete.read_bytes()), archivos=archivos,
                   nuevos=nuevos, control={p.relative_to(control).as_posix(): huella(p.read_bytes())
                                           for p in control.rglob("*") if p.is_file()})
    (destino / "manifiesto.json").write_text(json.dumps(resumen, sort_keys=True, indent=2), encoding="utf-8")
    (destino / "SHA256.txt").write_text(resumen["zip"] + "  codigo.zip\n", encoding="ascii")
    return resumen


def verificar_o_guardar(usuario):
    # No sustituir un lote que el propietario haya revisado o modificado.
    with TemporaryDirectory(dir=RAIZ / ".local") as tmp:
        carpeta = Path(tmp) / "lote"
        carpeta.mkdir()
        manifiesto = construir(usuario, carpeta)
        if LOTE.exists():
            for p in carpeta.rglob("*"):
                if p.is_file() and p.read_bytes() != (LOTE / p.relative_to(carpeta)).read_bytes():
                    raise RuntimeError("El lote local existente difiere. Se conserva sin modificar.")
        else:
            carpeta.rename(LOTE)
    print("Paquete verificado:", LOTE, manifiesto["zip"], flush=True)
    return manifiesto


def enviar(host, manifiesto):
    # Solo enviar las adiciones. La VM reconstruye el resto desde su copia cotejada de 8.6.
    with ZipFile(LOTE / "codigo.zip") as z:
        nuevos = {n: z.read(n).decode() for n in manifiesto["nuevos"]}
    controles = {n: (LOTE / "control" / n).read_text(encoding="utf-8") for n in manifiesto["control"]}
    auxiliares = {n: fuente("scripts/produccion/" + n).decode() for n in
                  ("previa.py", "datos_previa.py", "ajustes_previa.py")}
    programa = (SCRIPTS / "produccion/mantenimiento.py").read_text(encoding="utf-8")
    datos = (manifiesto, nuevos, controles, auxiliares)
    # La orden remota es fija. El programa y las rutas viajan por stdin, nunca por el shell.
    entrada = ("DATOS = " + ascii(datos) + "\n" + programa).encode()
    ssh = ["ssh", "-T", "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
           "-o", "ForwardAgent=no", "-o", "ClearAllForwardings=yes", "-o", "ConnectTimeout=20",
           "-o", "ServerAliveInterval=20", "--", host,
           "cd ~/webpage_nueva && exec entorno/bin/python -I -B -u -"]
    sp.run(ssh, input=entrada, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_mutually_exclusive_group(required=True)
    opciones.add_argument("--local", metavar="USUARIO")
    opciones.add_argument("--preparar", metavar="USUARIO@VM")
    args = parser.parse_args()
    if args.preparar and not re.fullmatch(r"[a-z_][a-z0-9_-]*@[a-zA-Z0-9.-]+", args.preparar):
        parser.error("Se esperaba usuario@servidor.")
    usuario = args.local or args.preparar.split("@")[0]
    if not re.fullmatch(r"[a-z_][a-z0-9_-]*", usuario):
        parser.error("Usuario no válido.")
    manifiesto = verificar_o_guardar(usuario)
    if args.preparar:
        enviar(args.preparar, manifiesto)
