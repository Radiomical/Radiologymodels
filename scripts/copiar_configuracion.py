"""Copia de configuración por SSH. El ZIP sin cifrar solo existe en memoria."""
import argparse
from datetime import datetime
import getpass
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import zipfile

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

RAIZ = Path(__file__).resolve().parents[1]
MARCA = b"RMCONFIG1"
MAXIMO = 32 * 1024**2
NECESARIOS = {"proyecto/secrets/.env", "proyecto/Webb/secrets/.env", "nginx/nginx.conf",
              "systemd/gunicorn.service.txt", "systemd/nginx.service.txt", "cron/usuario.txt",
              "inventario/pip-freeze.txt", "inventario/paquetes.tsv", "inventario/permisos.json",
              "inventario/sistema.txt", "inventario/python.txt"}


def clave(frase, sal):
    """Derivar una clave de 256 bits con una sal distinta en cada ejecución."""
    return Scrypt(salt=sal, length=32, n=2**16, r=8, p=1).derive(frase.encode("utf-8"))


def cifrar(datos, frase):
    sal, nonce = os.urandom(16), os.urandom(12)
    cabecera = MARCA + sal + nonce
    return cabecera + AESGCM(clave(frase, sal)).encrypt(nonce, datos, cabecera)


def descifrar(datos, frase):
    if not datos.startswith(MARCA) or len(datos) < len(MARCA) + 44:
        raise ValueError("Formato incorrecto.")
    i = len(MARCA)
    sal, nonce = datos[i:i+16], datos[i+16:i+28]
    return AESGCM(clave(frase, sal)).decrypt(nonce, datos[i+28:], datos[:i+28])


def verificar(datos):
    """Rechazar rutas inseguras, entradas repetidas y cualquier diferencia de contenido."""
    with zipfile.ZipFile(io.BytesIO(datos)) as z:
        nombres = z.namelist()
        if (len(nombres) != len(set(nombres)) or "inventario.json" not in nombres
                or sum(f.file_size for f in z.infolist()) > MAXIMO):
            raise ValueError("Inventario incorrecto.")
        informe = json.loads(z.read("inventario.json"))
        if set(nombres) != set(informe["sha256"]) | {"inventario.json"}:
            raise ValueError("El inventario y los archivos no coinciden.")
        for nombre, huella in informe["sha256"].items():
            if (PurePosixPath(nombre).is_absolute() or ".." in nombre.split("/")
                    or "\\" in nombre or ":" in nombre
                    or hashlib.sha256(z.read(nombre)).hexdigest() != huella):
                raise ValueError("Ruta o huella incorrecta.")
        faltan = NECESARIOS.difference(nombres)
        if not any(n.startswith("nginx/sites-enabled/") for n in nombres):
            faltan.add("nginx/sites-enabled")
        campos = {"nginx_validado", "nginx.service", "gunicorn.service", "gunicorn.socket",
                  "tareas_web", "tareas_drive", "tareas_pg_dump", "pg_dump", "portada", "js", "css"}
        estado = informe["estado"]
        if set(estado) != campos or any(v is not None and type(v) not in (int, bool) for v in estado.values()):
            raise ValueError("Estado público no válido.")
        # No incluir los nombres privados ni salidas de comandos en el informe compartible.
        return {"archivos": len(nombres) - 1, "faltan": sorted(faltan),
                "omisiones": len(informe["pendientes"]), "estado": informe["estado"]}


def descargar(host, activa=False):
    if not re.fullmatch(r"[a-zA-Z0-9_.]+@[a-zA-Z0-9.-]+", host):
        raise ValueError("Se esperaba usuario@servidor.")
    orden = ["ssh", "-T", "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
             "-o", "ClearAllForwardings=yes", "-o", "ForwardAgent=no", "-o", "ConnectTimeout=20",
             "-o", "ServerAliveInterval=20", "--", host,
             "cd ~/webpage && /usr/bin/python3 -I -B - --canal-ssh"]
    remoto = Path(__file__).with_name("inventario_configuracion.py").read_bytes()
    if activa:
        orden[-1] += " --activa"
    print("Conectando por SSH. Introduce la contraseña de la VM solo si SSH la pide.", flush=True)
    with subprocess.Popen(orden, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as ssh:
        try:
            ssh.stdin.write(remoto)
            ssh.stdin.close()
            datos = ssh.stdout.read(MAXIMO + 1)
            if len(datos) > MAXIMO or ssh.wait(timeout=20) or not datos.startswith(b"PK"):
                raise ValueError("SSH no devolvió un paquete válido.")
        finally:
            if ssh.poll() is None:
                ssh.kill()
    return datos


def guardar(datos, frase, carpeta):
    """Usar una carpeta nueva. Reabrir y autenticar desde disco antes de dar éxito."""
    carpeta = carpeta.resolve()
    if carpeta.is_relative_to(RAIZ):
        raise ValueError("La copia debe quedar fuera del repositorio.")
    resumen = verificar(datos)
    cifrado = cifrar(datos, frase)
    carpeta.mkdir(mode=0o700, exist_ok=False)
    destino = carpeta / "configuracion.rmenc"
    with destino.open("xb") as f:
        f.write(cifrado)
    leido = destino.read_bytes()
    if descifrar(leido, frase) != datos:
        raise ValueError("La lectura de comprobación no coincide.")
    (carpeta / "SHA256.txt").write_text(hashlib.sha256(leido).hexdigest() + "  configuracion.rmenc\n",
                                       encoding="ascii")
    # El informe público almacena únicamente contadores, estados y rutas fijas.
    (carpeta / "verificacion.json").write_text(json.dumps(resumen, indent=2), encoding="utf-8")
    print("Copia cifrada y verificada en", carpeta)
    return resumen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_mutually_exclusive_group(required=True)
    opciones.add_argument("--copiar", metavar="USUARIO@SERVIDOR")
    opciones.add_argument("--verificar", type=Path, metavar="ARCHIVO")
    opciones.add_argument("--recuperar", type=Path, metavar="ARCHIVO")
    parser.add_argument("--salida", type=Path, help="ZIP privado nuevo en un volumen cifrado para recuperación")
    args = parser.parse_args()
    if bool(args.recuperar) != bool(args.salida):
        parser.error("--recuperar y --salida se usan juntos.")
    if not sys.stdin.isatty():
        parser.error("Se necesita una terminal interactiva para proteger la frase.")
    if args.copiar:
        print("Elige una frase NUEVA de al menos 16 caracteres y guárdala en tu gestor de contraseñas.")
        frase = getpass.getpass("Frase de cifrado local (no se muestra): ")
        if len(frase.strip()) < 16 or frase != getpass.getpass("Repite la frase: "):
            raise ValueError("Frase demasiado corta o distinta. Repite el comando.")
        carpeta = RAIZ.parent / datetime.now().strftime("Configuracion-VM-%Y%m%d-%H%M%S")
        resumen = guardar(descargar(args.copiar), frase, carpeta)
    else:
        archivo = args.verificar or args.recuperar
        datos = descifrar(archivo.read_bytes(), getpass.getpass("Frase de la copia: "))
        resumen = verificar(datos)
        if args.recuperar:
            ruta = args.salida.resolve()
            if ruta.is_relative_to(RAIZ) or ruta.suffix.lower() != ".zip":
                raise ValueError("Selecciona un ZIP nuevo fuera del proyecto.")
            with ruta.open("xb") as f:
                f.write(datos)
            print("ZIP descifrado. Mantener fuera de Git y de carpetas compartidas.")
    print(json.dumps(resumen, indent=2))
    if resumen["faltan"] or resumen["omisiones"]:
        sys.exit("Copia parcial. Revisar omisiones antes de confiar en ella.")


if __name__ == "__main__":
    try:
        main()
    except InvalidTag:
        sys.exit("Frase incorrecta o copia alterada.")
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, subprocess.SubprocessError) as error:
        sys.exit("No se pudo completar la operación. " + type(error).__name__
                 + (". " + str(error) if type(error) is ValueError else ""))
