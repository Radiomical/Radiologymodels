"""Generar con Django y el ZIP revisado las huellas de los estáticos esperados."""
import hashlib
import json
from pathlib import Path
import secrets
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


def inventario():
    paquete = Path("/lote/codigo.zip")
    if hashlib.sha256(paquete.read_bytes()).hexdigest() != "db17282af1b36bde8100663104efc067a105725f034cd8722cdeae1e2b4bdf11":
        raise RuntimeError("Revisar el ZIP de 8.7.5.")
    with TemporaryDirectory(dir="/tmp") as tmp:
        base = Path(tmp)
        with ZipFile(paquete) as z:
            z.extractall(base / "codigo")
        estaticos = base / "static"
        env = dict(PATH="/usr/bin:/bin", PYTHONPATH="/pruebas", CLAVE_PREVIA=secrets.token_urlsafe(64),
                   DJANGO_SETTINGS_MODULE="ajustes_previa", RECURSOS_PREVIA=str(estaticos))
        sp.run([sys.executable, "-B", "manage.py", "collectstatic", "--noinput", "-v0"],
               cwd=base / "codigo", env=env, check=True, stdout=sp.DEVNULL)
        return {p.relative_to(estaticos).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in estaticos.rglob("*") if p.is_file()}


if __name__ == "__main__":
    print(json.dumps(inventario(), sort_keys=True))
