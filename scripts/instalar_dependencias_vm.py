"""Instalar únicamente las ruedas verificadas de 8.5.3 en el entorno paralelo."""
import argparse
import hashlib
import io
from pathlib import Path
import re
import subprocess
import sys
import tarfile

from scripts.preparar_python_vm import ESTADO, RAIZ, SHA256, UBUNTU, comando

LOTE = RAIZ / ".local/deps853"
REQUISITOS = RAIZ / "requirements-production.txt"


def empaquetar():
    """Aceptar exactamente una rueda por huella y ninguna dependencia ajena al lote."""
    contenido = REQUISITOS.read_bytes()
    lineas = [l.strip() for l in contenido.decode().splitlines() if l.strip() and not l.startswith("#")]
    esperadas = set()
    for linea in lineas:
        m = re.fullmatch(r"[a-z0-9-]+==[a-zA-Z0-9.]+ --hash=sha256:([a-f0-9]{64})", linea)
        if not m:
            raise ValueError("Formato de dependencia no permitido.")
        esperadas.add(m[1])
    archivos = sorted((LOTE / "wheels").glob("*.whl"))
    if not lineas or len(archivos) != len(lineas):
        raise ValueError("Faltan ruedas o hay archivos adicionales.")
    salida = io.BytesIO()
    with tarfile.open(fileobj=salida, mode="w") as tar:
        for f in [REQUISITOS, *archivos]:
            if f.is_symlink() or not re.fullmatch(r"[a-zA-Z0-9_.+-]+", f.name):
                raise ValueError("Nombre de archivo no permitido.")
            datos = contenido if f == REQUISITOS else f.read_bytes()
            if f != REQUISITOS:
                huella = hashlib.sha256(datos).hexdigest()
                if huella not in esperadas:
                    raise ValueError("Huella inesperada para " + f.name)
                esperadas.remove(huella)
            entrada = tarfile.TarInfo(f.name)
            entrada.size = len(datos)
            entrada.mode = 0o600
            tar.addfile(entrada, io.BytesIO(datos))
    if esperadas:
        raise ValueError("Lote incompleto.")
    return salida.getvalue()


INICIO = r"""
set -euo pipefail
umask 077
export PATH=/usr/bin:/bin
unset VIRTUAL_ENV PYTHONHOME PYTHONPATH
test "$(id -u)" != 0
cd "$HOME/webpage_nueva"
test "$(pwd -P)" = "$HOME/webpage_nueva"
test ! -L entorno && test ! -L python || exit 20
test -x entorno/bin/python
"""

# Solo se elimina el directorio temporal creado aquí. No se toca el proyecto activo.
INSTALAR = r"""
tmp=$(mktemp -d "$HOME/webpage_nueva/.lote-XXXXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
cat > "$tmp/lote.tar"
echo "__HUELLA__  $tmp/lote.tar" | sha256sum --check --status || exit 21
tar --no-same-owner -xf "$tmp/lote.tar" -C "$tmp"
python="$HOME/webpage_nueva/entorno/bin/python"
"$python" -I -B - "$tmp/requirements-production.txt" <<'PY'
from importlib.metadata import distributions
from pathlib import Path
import re, sys
assert sys.version_info[:3] == (3,12,16)
assert Path(sys.prefix).resolve() == Path.cwd() / "entorno"
assert Path(sys.base_prefix).resolve() == Path.cwd() / "python"
esperado = dict(l.split()[0].split("==") for l in Path(sys.argv[1]).read_text().splitlines() if l and not l.startswith("#"))
for d in distributions():
    nombre = re.sub("[-_.]+", "-", d.name).lower()
    if nombre != "pip" and esperado.get(nombre) != d.version:
        sys.exit("El entorno ya contiene otra instalación. Revisar antes de continuar.")
PY
"$python" -I -B -m pip --isolated install --disable-pip-version-check --quiet --no-cache-dir \
    --no-index --only-binary=:all: --require-hashes --find-links="$tmp" -r "$tmp/requirements-production.txt"
"$python" -I -B -m pip --isolated --disable-pip-version-check check
"$python" -I -B - "$tmp/requirements-production.txt" <<'PY'
import re, sys
from pathlib import Path
from importlib.metadata import distributions
import django, gunicorn, psycopg2, ssl, dash, googletrans
from PIL import Image
esperado = dict(l.split()[0].split("==") for l in Path(sys.argv[1]).read_text().splitlines() if l and not l.startswith("#"))
actual = {re.sub("[-_.]+", "-", d.name).lower(): d.version for d in distributions()}
assert esperado == actual, "Las versiones instaladas no coinciden con el archivo aprobado."
assert ssl.create_default_context().get_ca_certs(), "Revisar el almacén de certificados."
print(len(actual), "paquetes verificados. Django", django.get_version(), "Gunicorn", gunicorn.__version__)
PY
"""
FINAL = r"""
despues=$(estado_web) || exit 11
test "$antes" = "$despues" || { echo "Revisar servicios de la web original." >&2; exit 12; }
echo "Dependencias verificadas. Python anterior y procesos principales sin cambios."
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_mutually_exclusive_group(required=True)
    opciones.add_argument("--ensayar", action="store_true")
    opciones.add_argument("--instalar", metavar="USUARIO@VM")
    args = parser.parse_args()
    datos = empaquetar()
    instalar = INSTALAR.replace("__HUELLA__", hashlib.sha256(datos).hexdigest())
    if args.ensayar:
        # Mismo binario y guion de instalación. Sin servidor SSH ni servicios de producción.
        interprete = LOTE / "python.tar.gz"
        if hashlib.sha256(interprete.read_bytes()).hexdigest() != SHA256:
            raise ValueError("Revisar el intérprete de ensayo.")
        certificados = Path(r"C:\Program Files\Microsoft SDKs\Azure\CLI2\Lib\site-packages\certifi\cacert.pem")
        preparar = """
set -eu
mkdir /tmp/webpage_nueva
cd /tmp/webpage_nueva
tar -xzf /python.tar.gz
python/bin/python3.12 -I -m venv --copies entorno
"""
        orden = ["docker", "--context", "desktop-linux", "run", "--rm", "--pull=never", "--network", "none",
                 "--read-only", "-i", "--user", "1000:1000", "--tmpfs", "/tmp:exec,mode=1777,size=1400m",
                 "-e", "HOME=/tmp", "-e", "SSL_CERT_FILE=/cert.pem", "-v", f"{certificados}:/cert.pem:ro",
                 "-v", f"{interprete}:/python.tar.gz:ro",
                 UBUNTU, "bash", "-c", comando(preparar + INICIO + instalar)]
    else:
        if not re.fullmatch(r"[a-zA-Z0-9_.]+@[a-zA-Z0-9.-]+", args.instalar):
            raise ValueError("Se esperaba usuario@servidor.")
        print("Lote verificado. Introduce la contraseña solo si la pide SSH.", flush=True)
        orden = ["ssh", "-T", "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
                 "-o", "ForwardAgent=no", "-o", "ClearAllForwardings=yes", "-o", "ConnectTimeout=20",
                 "--", args.instalar, comando(INICIO + ESTADO + instalar + FINAL)]
    subprocess.run(orden, input=datos, check=True)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(f"Instalación incompleta (código {error.returncode}). Revisar la salida antes de continuar.")
    except (OSError, ValueError) as error:
        sys.exit(str(error))
