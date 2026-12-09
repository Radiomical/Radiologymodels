"""Instalar CPython y crear un entorno vacío junto a la web, sin privilegios ni cambios de servicio."""
import argparse
import base64
import hashlib
from pathlib import Path
import re
import subprocess
import sys
import urllib.request

RAIZ = Path(__file__).resolve().parents[1]
NOMBRE = "cpython-3.12.16+20261208-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz"
SHA256 = "540c6895268822c90e4e285ce22badfce6846c3b36cf8aef62be97cd081a6b0b"
URL = "https://github.com/astral-sh/python-build-standalone/releases/download/20261208/" + NOMBRE.replace("+", "%2B")
UBUNTU = "ubuntu@sha256:8feb4d8ca5354def3d8fce243717141ce31e2c428701f6682bd2fafe15388214"

# El canal de entrada transporta solo el archivo. No usar sudo, actualizar apt,
# cambiar PATH de la sesión ni tocar la configuración de los servicios.
INICIO = r"""
set -euo pipefail
umask 077
export PATH=/usr/bin:/bin
unset PYTHONHOME PYTHONPATH VIRTUAL_ENV
test "$(id -u)" != 0
test "$(uname -m)" = x86_64
test "$(getconf GNU_LIBC_VERSION)" = 'glibc 2.31'
cd "$HOME"
destino="$HOME/webpage_nueva"
if [ -e "$destino" ] || [ -L "$destino" ]; then
    echo "La carpeta de destino ya existe. Se conserva intacta." >&2
    exit 17
fi
"""
ESTADO = r"""
estado_web() {
    test -f "$HOME/webpage/manage.py" || return 1
    "$HOME/webpage/appprojectenv/bin/python" -I -B -V || return 1
    systemctl is-active --quiet nginx || return 1
    systemctl is-active --quiet gunicorn || return 1
    systemctl show -p MainPID --value nginx gunicorn
}
antes=$(estado_web) || exit 10
test -s /etc/ssl/certs/ca-certificates.crt || { echo "Falta el almacén TLS de Ubuntu." >&2; exit 13; }
# El Python portátil puede buscar las raíces en otra ruta. Limitar el ajuste a este proceso.
export SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt
"""
INSTALAR = r"""
archivo=$(mktemp "$HOME/.rm-python-XXXXXXXX")
trap 'rm -f -- "$archivo"' EXIT
cat > "$archivo"
echo "__SHA__  $archivo" | sha256sum --check --status || {
    echo 'La huella recibida no coincide. Instalación cancelada.' >&2
    exit 18
}
# El venv guarda rutas absolutas. Crearlo desde el principio en su ruta definitiva.
mkdir -m 700 "$destino"
tar -xzf "$archivo" --no-same-owner -C "$destino"
cd "$destino"
./python/bin/python3.12 -I -B -m venv --copies entorno
./entorno/bin/python -I -B -c '
import bz2, ctypes, lzma, pathlib, sqlite3, ssl, sys, venv, zlib
assert sys.version_info[:3] == (3, 12, 16)
assert pathlib.Path(sys.prefix) == pathlib.Path.cwd() / "entorno"
assert pathlib.Path(sys.base_prefix).resolve() == pathlib.Path.cwd() / "python"
print("Python", sys.version.split()[0], "en", sys.prefix)
print(ssl.OPENSSL_VERSION, "SQLite", sqlite3.sqlite_version)
'
./entorno/bin/python -I -B -m pip --isolated --disable-pip-version-check check
""".replace("__SHA__", SHA256)
FINAL = r"""
./entorno/bin/python -I -B -c 'import ssl; assert ssl.create_default_context().get_ca_certs(), "Revisar certificados raíz"'
printf '%s\n' "SSL_CERT_FILE=$SSL_CERT_FILE" > "$destino/entorno-tls.conf"
despues=$(estado_web) || exit 11
test "$antes" = "$despues" || { echo "Revisar el estado de los servicios originales." >&2; exit 12; }
echo "Entorno paralelo verificado. Python anterior y procesos principales de Nginx y Gunicorn sin cambios."
"""


def paquete():
    """Usar la copia verificada de Windows o descargar exactamente la misma compilación."""
    ruta = RAIZ / ".local/python85" / NOMBRE
    if ruta.is_file():
        datos = ruta.read_bytes()
    else:
        with urllib.request.urlopen(URL, timeout=90) as respuesta:
            datos = respuesta.read(30506566)
    if hashlib.sha256(datos).hexdigest() != SHA256:
        raise ValueError("Huella del paquete local incorrecta.")
    return datos


def comando(programa):
    """Enviar el guion sin depender de las comillas de PowerShell o los saltos de línea."""
    codigo = base64.b64encode(programa.encode("utf-8")).decode("ascii")
    return 'bash -c "$(printf %s ' + codigo + ' | base64 -d)"'


def ensayar(datos):
    """Ubuntu 20.04 sin red ni acceso al proyecto. Simular únicamente el directorio personal."""
    orden = ["docker", "run", "--pull=never", "--rm", "-i", "--network", "none",
             "--read-only", "--user", "1000:1000", "--tmpfs", "/tmp:exec,mode=1777,size=768m",
             "-e", "HOME=/tmp", UBUNTU, "bash", "-c"]
    # Verificar en la misma sesión que una segunda ejecución se niega a sobrescribir.
    programa = comando(INICIO + INSTALAR)
    subprocess.run(orden + [programa + " && { " + programa + ' </dev/null; test "$?" = 17; }'],
                   input=datos, check=True)
    fallo = subprocess.run(orden + [programa], input=b"archivo alterado")
    if fallo.returncode != 18:
        raise RuntimeError("Falló la prueba de integridad.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_mutually_exclusive_group(required=True)
    opciones.add_argument("--ensayar", action="store_true")
    opciones.add_argument("--instalar", metavar="USUARIO@VM")
    args = parser.parse_args()
    datos = paquete()
    if args.ensayar:
        ensayar(datos)
        print("Ensayo local completado. Se rechazaron el destino existente y el archivo alterado.")
        return
    if not re.fullmatch(r"[a-zA-Z0-9_.]+@[a-zA-Z0-9.-]+", args.instalar):
        raise ValueError("Se esperaba usuario@servidor.")
    print("Paquete verificado. SSH puede solicitar la contraseña de la VM.", flush=True)
    subprocess.run(["ssh", "-T", "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
                    "-o", "ForwardAgent=no", "-o", "ClearAllForwardings=yes", "-o", "ConnectTimeout=20",
                    "--", args.instalar, comando(INICIO + ESTADO + INSTALAR + FINAL)], input=datos, check=True)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(f"Operación incompleta (código {error.returncode}). Revisar la salida, sin borrar la carpeta.")
    except (OSError, ValueError, RuntimeError) as error:
        sys.exit(str(error))
