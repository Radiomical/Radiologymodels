"""Enviar únicamente la plantilla y el preparador de la candidata por SSH."""
import argparse
import importlib.util
from pathlib import Path
import re
import subprocess
import sys

CARPETA = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("pg", CARPETA / "copiar_postgresql.py")
pg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pg)


def parametros():
    """Reutilizar el contraste de la zona y el servidor de la copia lógica."""
    servidores = [s for s in pg.consultar_azure("postgres", "flexible-server", "list")
                  if s.get("state") == "Ready" and str(s.get("version")) == "18"]
    if len(servidores) != 1:
        raise RuntimeError("Revisar la suscripción antes de preparar la configuración.")
    zona = servidores[0]["network"]["privateDnsZoneArmResourceId"].strip("/").split("/")
    if len(zona) != 8 or not all(re.fullmatch(r"[a-zA-Z0-9_.-]+", zona[i]) for i in (3, 7)):
        raise RuntimeError("Zona privada no reconocida.")
    registros = pg.consultar_azure("network", "private-dns", "record-set", "a", "list",
                                   "--resource-group", zona[3], "--zone-name", zona[7])
    if len(registros) != 1:
        raise RuntimeError("Revisar los registros A de la zona privada.")
    alias = pg.normalizar_host(registros[0]["fqdn"], privado=True)
    oficial, ip = pg.servidor_azure(alias)
    plantilla = (CARPETA / "produccion/gunicorn-rm.service").read_text(encoding="utf-8")
    return dict(alias=alias, oficial=oficial, ip=ip, plantilla=plantilla)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino")
    args = parser.parse_args()
    if not re.fullmatch(r"[a-zA-Z0-9_.]+@[a-zA-Z0-9.-]+", args.destino):
        raise ValueError("Se esperaba usuario@servidor.")
    datos = parametros()
    programa = (CARPETA / "produccion/preparar_directorios.py").read_text(encoding="utf-8")
    orden = ["ssh", "-T", "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
             "-o", "ForwardAgent=no", "-o", "ClearAllForwardings=yes", "-o", "ConnectTimeout=20",
             "--", args.destino, "cd ~/webpage_nueva && entorno/bin/python -I -B -"]
    subprocess.run(orden, input=("PARAMETROS = " + repr(datos) + "\n" + programa).encode(), check=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        sys.exit(str(error) if type(error) is RuntimeError else "Preparación incompleta. " + type(error).__name__)
