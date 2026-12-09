"""Ensayo integral sin SSH. Solo admite el contenedor desechable del proyecto."""
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import sys
from unittest.mock import patch

import archivar_89 as a
import migraciones as m
import probar_datos_88


def probar():
    if os.listdir("/sys/class/net") != ["lo"] or Path("/tmp/pgdata").exists():
        raise RuntimeError("Solo contenedor aislado.")
    ejecutar = m.ejecutar
    volcado = []

    def capturar(*orden, **kwargs):
        if orden[0] == "pg_ctl" and orden[-1] == "stop":
            volcado.append(ejecutar("pg_dump", "-Fc", "ensayo"))
        return ejecutar(*orden, **kwargs)

    with patch.object(m, "ejecutar", capturar):
        probar_datos_88.probar()
    os.chdir("/tmp")
    Path("/tmp/pgdata").rename("/tmp/pg_anterior")
    m.RAIZ.rename(Path("/tmp") / a.CODIGO)
    Path("/tmp/publico/static").mkdir(parents=True)
    datos, _ = a.paquete(Path("/tmp"))
    cabecera = json.dumps([len(datos), [hashlib.sha256(b"ensayo.png").hexdigest()]]).encode() + b"\n"
    sp.run([sys.executable, "-B", "/pruebas/restaurar_89.py", "--publicacion"],
           input=cabecera + datos + volcado[0], check=True)


if __name__ == "__main__":
    probar()
