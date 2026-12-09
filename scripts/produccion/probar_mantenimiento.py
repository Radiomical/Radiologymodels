"""Ensayo sin red con ambos paquetes montados en modo de solo lectura."""
import json
import os
from pathlib import Path
import secrets
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from mantenimiento import exigir, preparar


def probar(raiz):
    lote = Path("/lote")
    m = json.loads((lote / "manifiesto.json").read_text())
    with ZipFile(lote / "codigo.zip") as z:
        nuevos = {n: z.read(n).decode() for n in m["nuevos"]}
    controles = {n: (lote / "control" / n).read_text() for n in m["control"]}
    auxiliares = {n: Path(__file__).with_name(n).read_text()
                  for n in ("previa.py", "datos_previa.py", "ajustes_previa.py")}
    datos = (m, nuevos, controles, auxiliares)
    for n in ("codigo/MediaPrivada", "codigo/.local/transferencias", "codigo/.local/respaldos-articulos",
              "privado", "publico/static", "preparacion"):
        (raiz / n).mkdir(parents=True)
    (raiz / "privado/conexion.json").write_text(json.dumps(dict(DB_HOST="prueba.postgres.database.azure.com",
        SECRET_KEY=secrets.token_hex(40), DB_NAME="prueba", DB_USER="local", DB_PASSWORD=secrets.token_hex())))
    with ZipFile("/base/codigo.zip") as z:
        z.extractall(raiz / "codigo")
    sp.run([sys.executable, "-B", "manage.py", "collectstatic", "--noinput", "-v0"], cwd=raiz / "codigo",
           env=dict(PYTHONPATH="/pruebas", DJANGO_SETTINGS_MODULE="ajustes_previa",
                    CLAVE_PREVIA=secrets.token_hex(40), RECURSOS_PREVIA=str(raiz / "publico/static")), check=True)
    preparar(raiz, datos, docker=True)
    preparar(raiz, datos, docker=True)
    for n in ("codigo-6f09ee4", "codigo"):
        prueba = raiz / n / "imprevisto"
        prueba.write_text("conservar")
        try:
            preparar(raiz, datos, docker=True)
        except RuntimeError as error:
            exigir("contiene cambios" in str(error) or "8.6 difiere" in str(error), "Fallo imprevisto.")
            exigir(prueba.read_text() == "conservar", "Se ha sobrescrito un cambio.")
        else:
            raise RuntimeError("Se aceptó un árbol alterado.")
    print("Repetición y rechazo de cambios en ambos árboles verificados.")


if __name__ == "__main__":
    os.umask(0o077)
    with TemporaryDirectory(dir="/tmp") as tmp:
        probar(Path(tmp))
