"""Ensayar 8.7.1 a 8.7.3 en Docker Desktop local. Sin SSH, red ni acceso a Azure."""
import argparse
import getpass
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

SCRIPTS = Path(__file__).resolve().parent
RAIZ = SCRIPTS.parent
DOCKER = ["docker", "--context", "desktop-linux"]
IMAGEN = "radiologymodels-ensayo:migraciones87"


def modulo(nombre):
    # El Python de Azure CLI se ejecuta con -I. Importar únicamente los auxiliares esperados.
    spec = importlib.util.spec_from_file_location(nombre, SCRIPTS / (nombre + ".py"))
    lector = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lector)
    return lector


def comprobar(archivo):
    with archivo.open("rb") as f:
        huella = hashlib.file_digest(f, "sha256").hexdigest()
    if archivo.with_name("SHA256.txt").read_text(encoding="ascii").split()[0] != huella:
        raise RuntimeError("La copia no coincide con su SHA-256.")


def leer_copia(archivo):
    if not sys.stdin.isatty():
        raise RuntimeError("Usa una terminal interactiva.")
    comprobar(archivo)
    lector = modulo("copiar_postgresql")
    frase = getpass.getpass("Frase de la copia cifrada (solo en esta consola): ")
    salida = io.BytesIO()
    try:
        # Solo enviar el volcado al contenedor después de autenticar el último bloque.
        lector.leer(archivo, frase, salida)
    except lector.InvalidTag:
        raise RuntimeError("Frase incorrecta o copia alterada.") from None
    return salida.getvalue()


def inventario(medios):
    if medios is None:
        nombres = ["ensayo.png"]
    else:
        comprobar(medios)
        # Contrastar nombres sin transferir al contenedor las imágenes históricas.
        with ZipFile(medios) as z:
            nombres = [n[6:] for n in z.namelist() if n.startswith("Media/") and not n.endswith("/")]
        if not nombres:
            raise RuntimeError("Falta Media en la copia.")
    return json.dumps([hashlib.sha256(n.encode()).hexdigest() for n in nombres]).encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_mutually_exclusive_group(required=True)
    opciones.add_argument("--sintetica", action="store_true")
    opciones.add_argument("--copia", type=Path)
    parser.add_argument("--medios", type=Path)
    args = parser.parse_args()
    if bool(args.copia) != bool(args.medios):
        parser.error("Indicar la base y los medios juntos.")
    contexto = sp.check_output(DOCKER + ["context", "inspect", "desktop-linux", "--format",
                                        "{{.Endpoints.docker.Host}}"], text=True).strip()
    if contexto != "npipe:////./pipe/dockerDesktopLinuxEngine":
        raise RuntimeError("Se requiere Docker Desktop local.")
    sp.run(DOCKER + ["image", "inspect", IMAGEN], check=True, stdout=sp.DEVNULL)
    volcado = leer_copia(args.copia) if args.copia else b""
    print("Cotejando archivos y preparando borradores desde SQLite en memoria…", flush=True)
    codigo = modulo("ensayar_vm").cargar()
    medios = inventario(args.medios)
    editorial = sp.check_output([RAIZ / ".venv/Scripts/python.exe", "-B", "-m", "scripts.origen_migraciones"],
                                cwd=RAIZ, stderr=sp.DEVNULL)
    partes = [codigo, editorial, medios, volcado]
    modo = "copia" if args.copia else "sintetica"
    print("Restaurando y comprobando en PostgreSQL temporal sin red…", flush=True)
    with TemporaryDirectory(dir=RAIZ / ".local") as carpeta:
        # Solo montar scripts de prueba. Todos los datos entran por stdin y residen en tmpfs.
        for nombre in ("ensayar_vm.py", "verificar_transferencia.py", "produccion/ajustes_previa.py",
                       "produccion/migraciones.py"):
            (Path(carpeta) / Path(nombre).name).write_bytes((SCRIPTS / nombre).read_bytes())
        orden = DOCKER + ["run", "--rm", "-i", "--network=none", "--read-only", "--pull=never",
                          "--log-driver=none", "--security-opt=no-new-privileges", "--user=postgres",
                          "--memory=7g", "--memory-swap=7g", "--tmpfs=/tmp:rw,mode=1777,size=6g",
                          "-v", carpeta + ":/pruebas:ro", "--entrypoint", "python", IMAGEN,
                          "-B", "/pruebas/migraciones.py", modo]
        entrada = (json.dumps(list(map(len, partes))) + "\n").encode() + b"".join(partes)
        resultado = sp.run(orden, input=entrada, stdout=sp.PIPE, stderr=sp.DEVNULL if args.copia else None,
                           check=True)
    informe = json.loads(resultado.stdout.splitlines()[-1])
    print("Resultado", modo, informe)
    if args.copia:
        # Guardar solo contadores e identificadores técnicos, sin rutas de pacientes, SQL ni texto editorial.
        destino = RAIZ / ".local" / "resultado_87.json"
        destino.write_text(json.dumps(informe, indent=2), encoding="utf-8")
    if informe.get("paso") != "completo" or "error" in informe:
        raise RuntimeError("Ensayo incompleto. Revisar la etapa indicada.")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError, OSError, sp.SubprocessError) as error:
        sys.exit(str(error) if isinstance(error, RuntimeError) else "Ensayo interrumpido. " + type(error).__name__)
