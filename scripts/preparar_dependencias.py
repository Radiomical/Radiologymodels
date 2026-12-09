"""Recomponer y auditar en Windows el lote Linux sin modificar los entornos de Django."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
import urllib.request

from scripts.instalar_dependencias_vm import LOTE, REQUISITOS, empaquetar
from scripts.preparar_python_vm import paquete

FUENTE_DPD = "5db0f68abf2f8d3b0219876b6bac78eca1e311ae71062ea7531508f10f28f6b5"


def descargar(url):
    with urllib.request.urlopen(url, timeout=60) as respuesta:
        return respuesta.read()


def construir_dpd(destino, datos):
    """PyPI publica solo el código fuente. Fijar fecha y semilla para repetir la rueda."""
    with TemporaryDirectory(dir=LOTE) as tmp:
        carpeta = Path(tmp)
        (carpeta / "dpd_components-0.2.0.tar.gz").write_bytes(datos)
        subprocess.run(["docker", "--context", "desktop-linux", "run", "--rm", "--pull=never",
                        "--network", "none", "--read-only", "--tmpfs", "/tmp:exec,mode=1777,size=256m",
                        "--user", "1000:1000", "-e", "HOME=/tmp", "-e", "SOURCE_DATE_EPOCH=1704067200",
                        "-e", "PYTHONHASHSEED=0", "-v", f"{carpeta}:/salida", "--entrypoint", "python",
                        "radiologymodels-ensayo:django52", "-m", "pip", "wheel", "--no-build-isolation",
                        "--no-index", "--no-deps", "--wheel-dir", "/salida",
                        "/salida/dpd_components-0.2.0.tar.gz"], check=True)
        return (carpeta / destino.name).read_bytes()


def comprobar(linea):
    nombre, version, huella = re.fullmatch(r"([a-z0-9-]+)==([\w.]+) --hash=sha256:([a-f0-9]{64})", linea).groups()
    ficha = json.loads(descargar(f"https://pypi.org/pypi/{nombre}/{version}/json"))
    avisos = [a["id"] for a in ficha["vulnerabilities"] if not a.get("withdrawn")]
    if avisos:
        raise ValueError(f"{nombre} requiere revisión de seguridad: {avisos}")
    construir = nombre == "dpd-components"
    esperado = FUENTE_DPD if construir else huella
    candidatos = [f for f in ficha["urls"] if not f["yanked"] and f["digests"]["sha256"] == esperado]
    if len(candidatos) != 1:
        raise ValueError(f"Revisar el archivo de {nombre} en PyPI.")
    origen = candidatos[0]
    archivo = "dpd_components-0.2.0-py3-none-any.whl" if construir else origen["filename"]
    if not re.fullmatch(r"[\w.+-]+\.whl", archivo):
        raise ValueError("Nombre de rueda incorrecto.")
    destino = LOTE / "wheels" / archivo
    if destino.exists():
        datos = destino.read_bytes()
    else:
        datos = descargar(origen["url"])
        if sha256(datos).hexdigest() != esperado:
            raise ValueError("Falló la integridad del origen de " + nombre)
        if construir:
            datos = construir_dpd(destino, datos)
    if sha256(datos).hexdigest() != huella:
        raise ValueError("Rueda distinta de la aprobada para " + nombre)
    if not destino.exists():
        with destino.open("xb") as nuevo:
            nuevo.write(datos)


def main():
    (LOTE / "wheels").mkdir(parents=True, exist_ok=True)
    lineas = [l.strip() for l in REQUISITOS.read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(comprobar, lineas))
    empaquetar()
    (LOTE / "python.tar.gz").write_bytes(paquete())
    shutil.copyfile(REQUISITOS, LOTE / REQUISITOS.name)
    (LOTE / ".dockerignore").write_text("*\n!python.tar.gz\n!wheels/\n!wheels/*.whl\n!requirements-production.txt\n")
    print(len(lineas), "versiones verificadas sin avisos vigentes en la consulta a PyPI.")


if __name__ == "__main__":
    main()
