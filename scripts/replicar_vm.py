"""Ensayo 7.5. Reconstruir la web anterior a Física RM sin importar datos reales."""

import hashlib
import json
import os
import secrets
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

RAIZ = Path(__file__).resolve().parents[1]
CONFIG = RAIZ / "scripts" / "replica"
REVISION = "c26978223f27f7262560a2f4e32d9d3bcf5f4cc9"
# Tras el diseño v1 se actualizaron estas tres plantillas. Sus huellas en la VM
# coinciden con la revisión de Git al normalizar los saltos de línea.
POSTERIORES = {"BUSCADORRX/templates/buscadorrx.html",
               "BUSCADORRX/templates/resultadosbuscadorrx.html", "templates/index.html"}


def preparar(destino):
    """Extraer solo el árbol versionado y los recursos v1 identificados en la web activa."""
    with TemporaryDirectory() as carpeta:
        archivo = Path(carpeta) / "codigo.zip"
        subprocess.run(["git", "archive", "--format=zip", "-o", str(archivo), REVISION],
                       cwd=RAIZ, check=True)
        with ZipFile(archivo) as codigo:
            for nombre in codigo.namelist():
                if nombre.startswith("static/") or nombre.endswith((".py", ".html", "referencias.json")):
                    codigo.extract(nombre, destino)

    prefijo = "RadiologyModels-diseno-v1/"
    with ZipFile(RAIZ.parent / "RadiologyModels-diseno-v1.zip") as paquete:
        for entrada in json.loads(paquete.read(prefijo + "manifest.json")):
            nombre = entrada["path"]
            if nombre in POSTERIORES:
                continue
            ruta = (destino / nombre).resolve()
            if not ruta.is_relative_to(destino) or ruta.suffix not in {".css", ".js", ".html"}:
                raise ValueError("Recurso no admitido en el paquete de diseño.")
            datos = paquete.read(prefijo + "archivos/" + nombre)
            if hashlib.sha256(datos).hexdigest() != entrada["after"]:
                raise ValueError("El diseño v1 no coincide con su inventario.")
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_bytes(datos)

    # Ajustar exclusivamente la expectativa de los nombres de los dos recursos de diseño.
    pruebas = destino / "cuestionario/tests.py"
    texto = pruebas.read_text(encoding="utf-8").replace("/static/main.js", "/static/radiologymodels-v1.js")
    pruebas.write_text(texto.replace("/static/assets/css/style.css", "/static/assets/css/radiologymodels-v1.css"),
                       encoding="utf-8")
    for nombre in ("cuestionario/test_regresion.py", "scripts/audit_static.py"):
        shutil.copyfile(RAIZ / nombre, destino / nombre)
    for nombre in ("ajustes_ensayo.py", "iniciar.py", "comprobar.py", "pruebas_vm.py"):
        shutil.copyfile(CONFIG / nombre, destino / nombre)


def main():
    # Fijar Docker Desktop local y un nombre de proyecto exclusivo por ejecución.
    docker = ["docker", "--context", "desktop-linux"]
    endpoint = subprocess.check_output(docker + ["context", "inspect", "desktop-linux", "--format",
                                                 "{{.Endpoints.docker.Host}}"], text=True).strip()
    if endpoint != "npipe:////./pipe/dockerDesktopLinuxEngine":
        raise RuntimeError("Se requiere Docker Desktop local.")
    with TemporaryDirectory(prefix="replica75-", dir=RAIZ / ".local") as carpeta:
        fuente = Path(carpeta).resolve()
        preparar(fuente)
        entorno = dict(os.environ, CLAVE_ENSAYO=secrets.token_urlsafe(36), FUENTE_ENSAYO=fuente.as_posix())
        compose = docker + ["compose", "-p", "rm75-" + secrets.token_hex(5), "-f", str(CONFIG / "compose.yaml")]

        def ejecutar(*args, obligatorio=True):
            subprocess.run([*compose, *args], env=entorno, check=obligatorio, cwd=CONFIG)

        try:
            ejecutar("up", "--build", "--wait", "--wait-timeout", "200")
            ejecutar("exec", "-T", "web", "python", "comprobar.py")
            ejecutar("exec", "-T", "web", "python", "-m", "django", "test",
                     "pruebas_vm", "cuestionario.test_regresion", "--noinput")
        except subprocess.CalledProcessError:
            ejecutar("logs", "--tail", "20", "web", "proxy", obligatorio=False)
            raise
        finally:
            # Solo se retiran los servicios y volúmenes del proyecto aleatorio anterior.
            ejecutar("down", "--volumes", "--timeout", "8")


if __name__ == "__main__":
    main()
