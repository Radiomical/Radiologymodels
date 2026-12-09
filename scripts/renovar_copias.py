"""8.7.5 · Renovar las tres copias fuera de Git sin detener servicios ni cambiar la VM."""
import argparse
from datetime import datetime
import getpass
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
from zipfile import ZipFile

RAIZ = Path(__file__).resolve().parents[1]


def modulo(nombre):
    spec = importlib.util.spec_from_file_location(nombre, RAIZ / "scripts" / (nombre + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


web = modulo("copiar_web_vm")
pg = modulo("copiar_postgresql")

# Reutilizar exactamente los criterios de selección del descargador de 8.2.
HUELLAS = web.INVENTARIO + r"""
for nombre in antes:
    h = hashlib.sha256()
    with os.fdopen(os.open(base / nombre, os.O_RDONLY | os.O_NOFOLLOW), "rb") as f:
        for bloque in iter(lambda: f.read(1024 * 1024), b""):
            h.update(bloque)
    huellas[nombre] = h.hexdigest()
if antes != inventario():
    raise RuntimeError("Cambios durante la lectura de la web.")
print(json.dumps(huellas, sort_keys=True))
"""


def ahora():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def renovar_web(host, anterior, destino):
    """No reutilizar el ZIP hasta comparar su inventario completo con una lectura nueva."""
    orden = ["ssh", "-T", "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
             "-o", "ForwardAgent=no", "-o", "ClearAllForwardings=yes", "-o", "ConnectTimeout=20",
             "-o", "ServerAliveInterval=20", "--", host, "cd ~/webpage && python3 -B -"]
    actuales = json.loads(sp.check_output(orden, input=HUELLAS.encode()))
    fecha = ahora()
    final = destino / "webpage.zip"
    with ZipFile(anterior) as z:
        iguales = actuales == json.loads(z.read("SHA256.json"))
    if iguales:
        destino.mkdir(mode=0o700)
        parcial = destino / "webpage.zip.parcial"
        shutil.copyfile(anterior, parcial)
        grupos = web.verificar(parcial)
        with ZipFile(parcial) as z:
            if actuales != json.loads(z.read("SHA256.json")):
                raise RuntimeError("El ZIP local cambió durante la comprobación.")
        parcial.rename(final)
        informe = dict(fecha=fecha, archivos=grupos, bytes=final.stat().st_size)
        (destino / "verificacion.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
    else:
        print("Hay diferencias. Se descargará el ZIP actualizado por SSH.")
        web.copiar(host, destino)
        informe = json.loads((destino / "verificacion.json").read_text(encoding="utf-8"))
    with final.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    (destino / "SHA256.txt").write_text(digest + "  webpage.zip\n", encoding="ascii")
    print("Web verificada.", informe["archivos"], flush=True)
    return informe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino")
    parser.add_argument("anterior", type=Path)
    args = parser.parse_args()
    if not sys.stdin.isatty() or not args.anterior.is_file():
        parser.error("Se requiere una consola interactiva y el ZIP anterior.")
    if shutil.disk_usage(RAIZ.parent).free < args.anterior.stat().st_size + 2**30:
        raise RuntimeError("Revisar el espacio disponible en Windows.")
    frase = getpass.getpass("Frase de cifrado para las dos copias privadas (mínimo 16 caracteres): ")
    if len(frase.strip()) < 16 or frase != getpass.getpass("Repite la frase: "):
        raise RuntimeError("Frase demasiado corta o distinta.")
    carpeta = RAIZ.parent / datetime.now().strftime("Mantenimiento-VM-%Y%m%d-%H%M%S")
    carpeta.mkdir(mode=0o700)
    print("Guardando en", carpeta, flush=True)
    resumen = {"inicio": ahora()}
    configuracion = carpeta / "configuracion"
    datos = pg.config.guardar(pg.config.descargar(args.destino), frase, configuracion)
    estado = datos["estado"]
    if datos["faltan"] or datos["omisiones"] or not all(estado[k] for k in (
            "nginx_validado", "nginx.service", "gunicorn.service")) or any(
            estado[k] != 200 for k in ("portada", "js", "css")):
        raise RuntimeError("Revisar la configuración y los servicios originales.")
    resumen["configuracion"] = ahora()
    acceso = pg.credenciales(configuracion / "configuracion.rmenc", frase)
    resumen["web"] = renovar_web(args.destino, args.anterior, carpeta / "web")
    resumen["inicio_pg"] = ahora()
    archivo = pg.copiar(args.destino, acceso, frase, carpeta / "postgresql")
    resumen["fin_pg"] = ahora()
    print("Probando la restauración de PostgreSQL sin red…", flush=True)
    resumen["postgresql"] = pg.ensayar(archivo, frase)
    (archivo.parent / "verificacion.json").write_text(json.dumps(resumen["postgresql"], indent=2), encoding="ascii")
    resumen["fin"] = ahora()
    resumen["escrituras_bloqueadas"] = False
    (carpeta / "resumen.json").write_text(json.dumps(resumen, indent=2), encoding="utf-8")
    print("Tres copias verificadas.", resumen["postgresql"])
    print("La web seguía abierta. Comprobar cambios antes de activar.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        sys.exit("Renovación incompleta. " + (str(error) if type(error) is RuntimeError else type(error).__name__))
