"""Reproducir la candidata y preparar Gunicorn privado sin redirigir tráfico."""
import argparse
import json
from pathlib import Path
import re
import subprocess as sp
import sys

from scripts.preparar_mantenimiento import LOTE, RAIZ, verificar_o_guardar

PRUEBAS = RAIZ / "scripts/produccion"


def preparar(usuario):
    m = verificar_o_guardar(usuario)
    docker = ["docker", "run", "--rm", "--network", "none", "--read-only",
              "--tmpfs", "/tmp:rw,mode=1777,size=1g", "-v", f"{LOTE}:/lote:ro",
              "-v", f"{PRUEBAS}:/pruebas:ro", "--entrypoint", "python",
              "radiologymodels-ensayo:retorno874", "-B"]
    inventario = json.loads(sp.check_output(docker + ["/pruebas/inventario_881.py"]))
    if len(inventario) != 1442:
        raise RuntimeError("Revisar el inventario de collectstatic.")
    unidad = (LOTE / "control/gunicorn-rm.service").read_bytes()
    datos = (usuario, unidad, m["archivos"], inventario)
    programa = (PRUEBAS / "instalar_881.py").read_text(encoding="utf-8")
    entrada = ("DATOS = " + ascii(datos) + "\n" + programa).encode()
    compile(entrada, "<instalador>", "exec")
    return entrada


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_mutually_exclusive_group(required=True)
    opciones.add_argument("--local", metavar="USUARIO")
    opciones.add_argument("--instalar", metavar="USUARIO@VM")
    args = parser.parse_args()
    if args.instalar and not re.fullmatch(r"[a-z_][a-z0-9_-]*@[a-zA-Z0-9.-]+", args.instalar):
        parser.error("Se esperaba usuario@servidor.")
    usuario = args.local or args.instalar.split("@")[0]
    if not re.fullmatch(r"[a-z_][a-z0-9_-]*", usuario):
        parser.error("Usuario no válido.")
    entrada = preparar(usuario)
    print("Inventario independiente de 1442 estáticos preparado.", flush=True)
    if args.instalar:
        # El instalador solo llega por stdin. No se ejecutan scripts de la cuenta SSH como root.
        ssh = ["ssh", "-T", "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
               "-o", "ForwardAgent=no", "-o", "ClearAllForwardings=yes", "-o", "ConnectTimeout=20",
               "-o", "ServerAliveInterval=20", "--", args.instalar,
               "cd / && exec sudo -n /usr/bin/python3 -I -B -u -"]
        if sp.run(ssh, input=entrada).returncode:
            sys.exit("Instalación incompleta. Revisar la salida antes de continuar.")


if __name__ == "__main__":
    main()
