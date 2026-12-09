"""Volcado por SSH con PostgreSQL 18. Cifrado en Windows y restauración solo en Docker aislado."""
import argparse
import base64
from contextlib import contextmanager
from datetime import datetime
import getpass
import hashlib
import importlib.util
import io
import ipaddress
import json
import os
from pathlib import Path
import re
import shlex
import socket
import subprocess
import sys
import zipfile

import certifi
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

# -I aísla el intérprete. Reutilizar el lector de configuración contiguo al script.
spec = importlib.util.spec_from_file_location("configuracion", Path(__file__).with_name("copiar_configuracion.py"))
config = importlib.util.module_from_spec(spec)
spec.loader.exec_module(config)
IMAGEN = "postgres:18.6-bookworm"
DOCKER = ["docker", "--context", "desktop-linux", "run", "--rm", "-i", "--pull=never",
          "--read-only", "--log-driver=none", "--security-opt=no-new-privileges", "--user", "postgres"]
MARCA = b"RMPGDUMP1"
BLOQUE = 1024 * 1024


def normalizar_host(valor, privado=False):
    """Validar la sintaxis. Un nombre privado requiere además comprobar el registro de Azure."""
    if not isinstance(valor, str) or not valor.isascii() or any(c in valor for c in "\x00\r\n"):
        return None
    nombre = valor.strip(" \t").lower().removesuffix(":5432").removesuffix(".")
    etiqueta = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    prefijo = rf"{etiqueta}\.{etiqueta}\.{etiqueta}" if privado else etiqueta
    return nombre if re.fullmatch(prefijo + r"\.postgres\.database\.azure\.com", nombre) else None


def consultar_azure(*orden):
    """La CLI devuelve los metadatos por una tubería privada sin imprimir identificadores."""
    resultado = subprocess.run(["az.cmd", *orden, "--only-show-errors", "--output", "json"],
                               capture_output=True, timeout=90)
    if resultado.returncode:
        raise RuntimeError("No se pudo consultar Azure CLI. Comprueba sesión y permisos de lectura DNS.")
    return json.loads(resultado.stdout)


def servidor_azure(alias):
    """Vincular el registro A exacto con la zona privada del servidor flexible."""
    print("Contrastando servidor y registro DNS privado con Azure…", flush=True)
    inventario = consultar_azure("postgres", "flexible-server", "list")
    candidatos = [s for s in inventario if s.get("state") == "Ready" and str(s.get("version")) == "18"]
    if len(candidatos) != 1:
        raise RuntimeError("No hay un único servidor PostgreSQL 18 identificable.")
    recurso = candidatos[0]
    canonico = normalizar_host(recurso.get("fullyQualifiedDomainName"))
    red = recurso.get("network") or {}
    zona_id = red.get("privateDnsZoneArmResourceId") or ""
    partes = zona_id.strip("/").split("/")
    if (not canonico or not red.get("delegatedSubnetResourceId") or len(partes) != 8
            or partes[6].lower() != "privatednszones" or not re.fullmatch(r"[a-zA-Z0-9_.-]+", partes[3])
            or not normalizar_host(alias, privado=True) or alias.split(".", 1)[1] != partes[7].lower()
            or partes[7].split(".")[0].lower() != canonico.split(".")[0]):
        raise RuntimeError("La zona privada del servidor no coincide con la configuración de Django.")
    registros = consultar_azure("network", "private-dns", "record-set", "a", "list",
                                "--resource-group", partes[3], "--zone-name", partes[7])
    direcciones = [a.get("ipv4Address") for r in registros
                   if normalizar_host(r.get("fqdn"), privado=True) == alias
                   and (r.get("id") or "").lower().startswith(zona_id.lower().rstrip("/") + "/a/")
                   for a in r.get("aRecords", [])]
    if len(direcciones) != 1 or not direcciones[0] or not ipaddress.IPv4Address(direcciones[0]).is_private:
        raise RuntimeError("No hay un registro A privado inequívoco para el destino de Django.")
    return canonico, direcciones[0]


# Reproducir la carga de dotenv de wsgi.py sin importar las aplicaciones ni abrir la base.
# No transmitir contraseñas ni imprimir el nombre de la base, usuario o servidor en la terminal.
COMPROBAR_VM = """
import hashlib, json, os, socket, sys
from dotenv import load_dotenv
load_dotenv('Webb/secrets/.env')
def huella(campo):
    return hashlib.sha256(os.environ.get(campo, '').encode()).hexdigest()
host = os.environ.get('DB_HOST')
def direcciones(nombre):
    try:
        return sorted(set(x[4][0] for x in socket.getaddrinfo(nombre, 5432, socket.AF_INET, socket.SOCK_STREAM)))
    except OSError:
        return []
dns = [direcciones(host), direcciones(sys.argv[1])] if host and len(sys.argv) > 1 else None
print(json.dumps([host, huella('DB_NAME'), huella('DB_USER'), os.environ.get('DB_PORT'), dns]), flush=True)
sys.stdin.buffer.read()
"""


def contrastar_vm(linea, acceso, ip_privada=None):
    """La identidad del servidor, la base y el usuario deben coincidir antes de pg_dump."""
    try:
        host, base, usuario, puerto, dns = json.loads(linea)
    except (ValueError, TypeError):
        raise RuntimeError("La VM no devolvió la identificación esperada de Django.") from None
    if ip_privada and dns != [[ip_privada], [ip_privada]]:
        raise RuntimeError("El alias y el nombre oficial no resuelven al registro privado de Azure desde la VM.")
    if not acceso[0] or normalizar_host(host, privado=bool(ip_privada)) != acceso[0]:
        raise RuntimeError("El destino de la VM no coincide con el servidor validado. No se envió la contraseña de PostgreSQL.")
    if puerto not in (None, "", "5432") or [base, usuario] != [
            hashlib.sha256(campo.encode()).hexdigest() for campo in acceso[1:3]]:
        raise RuntimeError("La base, el usuario o el puerto de la VM difieren de la copia.")


def credenciales(archivo, frase):
    """Abrir la copia en memoria y contrastar las dos rutas de Django."""
    datos = config.descifrar(archivo.read_bytes(), frase)
    if config.verificar(datos)["faltan"]:
        raise ValueError("Configuración incompleta.")
    with zipfile.ZipFile(io.BytesIO(datos)) as z:
        fuentes = [z.read(n).decode("utf-8-sig") for n in ("proyecto/Webb/secrets/.env", "proyecto/secrets/.env")]
    # Solo se comunican mediante tuberías privadas. Evitar cargar las variables en Windows.
    lector = """
import io,json,sys
from dotenv import dotenv_values
for contenido in json.load(sys.stdin):
    d=dotenv_values(stream=io.StringIO(contenido),interpolate=False)
    print(json.dumps([d.get(k) for k in ('DB_HOST','DB_NAME','DB_USER','DB_PASSWORD','DB_PORT')]))
"""
    resultado = subprocess.run([str(config.RAIZ / ".venv/Scripts/python.exe"), "-I", "-B", "-c", lector],
                               input=json.dumps(fuentes).encode(), capture_output=True, check=True)
    a, b = [json.loads(l) for l in resultado.stdout.splitlines()]
    if a[:3] != b[:3] or not all(a[:4]) or any(p[4] not in (None, "", "5432") for p in (a, b)):
        raise ValueError("Revisar el destino y el puerto de la base.")
    a[0] = normalizar_host(a[0]) or normalizar_host(a[0], privado=True)
    if not a[0]:
        raise ValueError("Nombre de la copia fuera de los formatos DNS admitidos.")
    if any(c in s for s in a[:4] for c in ("\x00", "\r", "\n", "$" + "{")) or "=" in a[1] or "://" in a[1]:
        raise ValueError("Formato de configuración no admitido.")
    return a[:4]


@contextmanager
def tunel(destino, acceso):
    """Abrir el puerto solo en loopback. Al cerrar stdin termina la sesión SSH."""
    if not re.fullmatch(r"[a-zA-Z0-9_.]+@[a-zA-Z0-9.-]+", destino):
        raise ValueError("Destino SSH no válido.")
    servidor = normalizar_host(acceso[0])
    ip_privada = None
    if not servidor:
        servidor, ip_privada = servidor_azure(acceso[0])
    programa = base64.b64encode(COMPROBAR_VM.encode()).decode("ascii")
    remoto = "cd ~/webpage && appprojectenv/bin/python -I -B -c " + shlex.quote(
        f'import base64; exec(base64.b64decode("{programa}"))')
    if ip_privada:
        remoto += " " + shlex.quote(servidor)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        puerto = s.getsockname()[1]
    orden = ["ssh", "-T", "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
             "-o", "ForwardAgent=no", "-o", "ExitOnForwardFailure=yes", "-o", "ConnectTimeout=20",
             "-o", "ServerAliveInterval=20", "-L", f"127.0.0.1:{puerto}:{servidor}:5432",
             "--", destino, remoto]
    with subprocess.Popen(orden, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as ssh:
        try:
            linea = ssh.stdout.readline(2048)
            if not linea:
                raise RuntimeError("La sesión SSH no devolvió la comprobación de la VM.")
            contrastar_vm(linea, acceso, ip_privada)
            yield puerto, servidor
        finally:
            ssh.stdin.close()
            try:
                ssh.wait(timeout=5)
            except subprocess.TimeoutExpired:
                ssh.kill()


# Los secretos no aparecen en los argumentos ni en docker inspect. PGHOST permite
# verificar el certificado de Azure aun cuando PGHOSTADDR dirija al túnel local.
VOLCAR = r"""
set -eu
read -r h
read -r d
read -r u
read -r p
read -r puerto
PGHOST=$(printf %s "$h" | base64 -d)
PGDATABASE=$(printf %s "$d" | base64 -d)
PGUSER=$(printf %s "$u" | base64 -d)
PGPASSWORD=$(printf %s "$p" | base64 -d)
PGHOSTADDR=$(getent ahostsv4 host.docker.internal | awk 'NR==1 {print $1}')
test -n "$PGHOSTADDR"
export PGHOST PGDATABASE PGUSER PGPASSWORD PGHOSTADDR PGPORT="$puerto"
export PGSSLMODE=verify-full PGSSLROOTCERT=/raices.pem PGCONNECT_TIMEOUT=20
export PGOPTIONS='-c default_transaction_read_only=on'
exec pg_dump --no-password --format=custom --lock-wait-timeout=10s
"""


def cifrar(flujo, archivo, frase):
    """Memoria acotada. La etiqueta final autentica todo el archivo."""
    sal, nonce = os.urandom(16), os.urandom(12)
    cabecera = MARCA + sal + nonce
    cifrador = Cipher(algorithms.AES(config.clave(frase, sal)), modes.GCM(nonce)).encryptor()
    cifrador.authenticate_additional_data(cabecera)
    if flujo.read(5) != b"PGDMP":
        raise RuntimeError("pg_dump no entregó un archivo PostgreSQL.")
    with archivo.open("xb") as f:
        f.write(cabecera)
        f.write(cifrador.update(b"PGDMP"))
        while bloque := flujo.read(BLOQUE):
            f.write(cifrador.update(bloque))
        f.write(cifrador.finalize())
        f.write(cifrador.tag)


def leer(archivo, frase, salida=None):
    """Verificar primero sin destino. Solo después repetir la lectura para restaurar."""
    with archivo.open("rb") as f:
        cabecera = f.read(len(MARCA) + 28)
        if not cabecera.startswith(MARCA) or archivo.stat().st_size < len(cabecera) + 21:
            raise ValueError("Copia truncada o de otro formato.")
        fin = f.seek(-16, 2)
        modo = modes.GCM(cabecera[-12:], f.read(16))
        descifrador = Cipher(algorithms.AES(config.clave(frase, cabecera[-28:-12])), modo).decryptor()
        descifrador.authenticate_additional_data(cabecera)
        f.seek(len(cabecera))
        while f.tell() < fin:
            bloque = f.read(min(BLOQUE, fin - f.tell()))
            if not bloque:
                raise ValueError("Lectura incompleta.")
            datos = descifrador.update(bloque)
            if salida is not None:
                salida.write(datos)
        descifrador.finalize()


def copiar(destino, acceso, frase, carpeta):
    """Solo publicar la copia si pg_dump terminó bien y la etiqueta GCM es correcta."""
    orden = DOCKER + ["--mount", "type=bind,src=" + certifi.where() + ",dst=/raices.pem,readonly",
                      "--entrypoint", "sh", IMAGEN, "-c", VOLCAR]
    parcial = carpeta / "base.rmenc.parcial"
    final = carpeta / "base.rmenc"
    with tunel(destino, acceso) as (puerto, servidor):
        carpeta.mkdir(mode=0o700, exist_ok=False)
        print("Túnel abierto. Descargando y cifrando PostgreSQL…", flush=True)
        with subprocess.Popen(orden, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE) as p:
            from threading import Thread
            errores = bytearray()

            def drenar():
                # No volcar detalles de PostgreSQL en pantalla, disco ni registros de Docker.
                while bloque := p.stderr.read(4096):
                    errores.extend(bloque[:max(0, 32768 - len(errores))])

            lector = Thread(target=drenar, daemon=True)
            lector.start()
            try:
                # Conectar y comprobar el certificado con el FQDN oficial, incluso con DNS privado.
                for campo in [servidor, *acceso[1:]]:
                    p.stdin.write(base64.b64encode(campo.encode()) + b"\n")
                p.stdin.write(str(puerto).encode() + b"\n")
                p.stdin.close()
                cifrar(p.stdout, parcial, frase)
                if p.wait(timeout=40):
                    raise RuntimeError("Volcado incompleto.")
            except (RuntimeError, BrokenPipeError):
                if p.poll() is None:
                    p.kill()
                lector.join(timeout=3)
                for marca, motivo in ((b"certificate", "certificado TLS"), (b"password", "autenticación"),
                                      (b"permission denied", "permisos"), (b"lock timeout", "bloqueo"),
                                      (b"timeout", "tiempo de conexión"), (b"connection refused", "acceso al túnel")):
                    if marca in errores.lower():
                        raise RuntimeError("Fallo de pg_dump. Revisar " + motivo + ".") from None
                raise RuntimeError("No se completó el volcado por el túnel.") from None
            finally:
                if p.poll() is None:
                    p.kill()
                lector.join(timeout=3)
    leer(parcial, frase)
    parcial.rename(final)
    with final.open("rb") as f:
        huella = hashlib.file_digest(f, "sha256").hexdigest()
    (carpeta / "SHA256.txt").write_text(huella + "  base.rmenc\n", encoding="ascii")
    print("Copia cifrada autenticada en", final, flush=True)
    return final


# La instancia desechable escucha exclusivamente en un socket Unix del contenedor.
# Se omiten propietarios y permisos SOLO en el ensayo. Se conservan en el volcado.
RESTAURAR = r"""
set -eu
export PGDATA=/tmp/pgdata PGHOST=/tmp
initdb -D "$PGDATA" -A trust --encoding=UTF8 --no-locale </dev/null >/dev/null
pg_ctl -D "$PGDATA" -l /tmp/servidor.log -o "-c listen_addresses='' -k /tmp" -w start </dev/null >/dev/null
trap 'pg_ctl -D "$PGDATA" -m fast -w stop >/dev/null' EXIT
createdb ensayo </dev/null
pg_restore --exit-on-error --single-transaction --no-owner --no-acl -d ensayo >/dev/null
psql -XAt -v ON_ERROR_STOP=1 -d ensayo -c "SELECT
 (SELECT count(*) FROM pg_tables WHERE schemaname='public'),
 (SELECT count(*) FROM public.django_migrations),
 (SELECT count(*) FROM public.django_content_type);"
"""


def ensayar(archivo, frase):
    leer(archivo, frase)
    orden = DOCKER + ["--network", "none", "--tmpfs", "/tmp:rw,mode=1777,size=6g",
                      "--memory=7g", "--memory-swap=7g", "--entrypoint", "sh", IMAGEN, "-c", RESTAURAR]
    print("Restaurando en PostgreSQL local temporal, sin red…", flush=True)
    with subprocess.Popen(orden, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as p:
        try:
            leer(archivo, frase, p.stdin)
            p.stdin.close()
            resultado = p.stdout.read(128).strip()
            if p.wait(timeout=600) or not re.fullmatch(rb"\d+\|\d+\|\d+", resultado):
                raise RuntimeError("No se pudo validar la restauración local.")
        finally:
            if p.poll() is None:
                p.kill()
    valores = list(map(int, resultado.split(b"|")))
    if min(valores) < 1:
        raise RuntimeError("Revisar el contenido de Django.")
    return dict(zip(("tablas_public", "migraciones", "tipos_contenido"), valores))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_mutually_exclusive_group(required=True)
    opciones.add_argument("--copiar", metavar="USUARIO@VM")
    opciones.add_argument("--ensayar", type=Path, metavar="BASE_CIFRADA")
    parser.add_argument("--config", type=Path)
    args = parser.parse_args()
    if not sys.stdin.isatty() or bool(args.copiar) != bool(args.config):
        parser.error("Usar una terminal interactiva y --config solo con --copiar.")
    frase = getpass.getpass("Frase que guardaste para la copia de configuración: ")
    if args.copiar:
        acceso = credenciales(args.config, frase)
        print("Configuración verificada. Si SSH lo solicita, introduce la contraseña de la VM.", flush=True)
        carpeta = config.RAIZ.parent / datetime.now().strftime("PostgreSQL-VM-%Y%m%d-%H%M%S")
        archivo = copiar(args.copiar, acceso, frase, carpeta)
    else:
        archivo = args.ensayar
    resumen = ensayar(archivo, frase)
    if args.copiar:
        (archivo.parent / "verificacion.json").write_text(json.dumps(resumen, indent=2), encoding="ascii")
    print("Restauración local verificada.", resumen)


if __name__ == "__main__":
    try:
        main()
    except InvalidTag:
        sys.exit("Frase incorrecta o fichero alterado.")
    except (OSError, RuntimeError, ValueError, KeyError, zipfile.BadZipFile, subprocess.SubprocessError) as error:
        sys.exit("Operación incompleta. " + (str(error) if type(error) in (RuntimeError, ValueError)
                                            else type(error).__name__))
