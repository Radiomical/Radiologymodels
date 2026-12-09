"""Comparar versiones de Python o Django con la misma web histórica y datos sintéticos."""

import argparse
import hashlib
import json
import os
import secrets
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory, mkdtemp
from zipfile import ZipFile

RAIZ = Path(__file__).resolve().parents[1]
CONFIG = RAIZ / "scripts" / "replica"
REVISION = "c26978223f27f7262560a2f4e32d9d3bcf5f4cc9"
# Tras el diseño v1 se actualizaron estas tres plantillas. Sus huellas en la VM
# coinciden con la revisión de Git al normalizar los saltos de línea.
POSTERIORES = {"BUSCADORRX/templates/buscadorrx.html",
               "BUSCADORRX/templates/resultadosbuscadorrx.html", "templates/index.html"}


def preparar(destino, fisica=False, revision_fisica="HEAD"):
    """Extraer solo el árbol versionado y los recursos v1 identificados en la web activa."""
    with TemporaryDirectory() as carpeta:
        archivo = Path(carpeta) / "codigo.zip"
        # La integración usa el código confirmado en la rama, nunca la SQLite ni los medios locales.
        revision = revision_fisica if fisica else REVISION
        subprocess.run(["git", "archive", "--format=zip", "-o", str(archivo), revision],
                       cwd=RAIZ, check=True)
        with ZipFile(archivo) as codigo:
            for nombre in codigo.namelist():
                if nombre.startswith("static/") or nombre.endswith((".py", ".html", "referencias.json")):
                    codigo.extract(nombre, destino)

    prefijo = "RadiologyModels-diseno-v1/"
    with ZipFile(RAIZ.parent / "RadiologyModels-diseno-v1.zip") as paquete:
        for entrada in json.loads(paquete.read(prefijo + "manifest.json")):
            nombre = entrada["path"]
            if nombre in POSTERIORES or (fisica and nombre == "templates/base_nav_footer.html"):
                continue
            ruta = (destino / nombre).resolve()
            if not ruta.is_relative_to(destino) or ruta.suffix not in {".css", ".js", ".html"}:
                raise ValueError("Recurso no admitido en el paquete de diseño.")
            datos = paquete.read(prefijo + "archivos/" + nombre)
            if hashlib.sha256(datos).hexdigest() != entrada["after"]:
                raise ValueError("El diseño v1 no coincide con su inventario.")
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_bytes(datos)

    if fisica:
        # Docker necesita los puntos de montaje antes de hacer el código de solo lectura.
        for carpeta in ("MediaPrivada", ".local"):
            (destino / carpeta).mkdir()
        # Conservar el enlace de Física RM y sus estilos bajo los nombres usados en la VM.
        base = destino / "templates/base_nav_footer.html"
        html = base.read_text(encoding="utf-8").replace("'main.js'", "'radiologymodels-v1.js'")
        base.write_text(html.replace("assets/css/style.css", "assets/css/radiologymodels-v1.css"), encoding="utf-8")
        shutil.copyfile(destino / "static/assets/css/style.css", destino / "static/assets/css/radiologymodels-v1.css")
        shutil.copyfile(CONFIG / "comprobar_fisica.py", destino / "comprobar_fisica.py")

    # Ajustar exclusivamente la expectativa de los nombres de los dos recursos de diseño.
    pruebas = destino / "cuestionario/tests.py"
    texto = pruebas.read_text(encoding="utf-8").replace("/static/main.js", "/static/radiologymodels-v1.js")
    pruebas.write_text(texto.replace("/static/assets/css/style.css", "/static/assets/css/radiologymodels-v1.css"),
                       encoding="utf-8")
    for nombre in ("cuestionario/test_regresion.py", "scripts/audit_static.py"):
        shutil.copyfile(RAIZ / nombre, destino / nombre)
    for nombre in ("ajustes_ensayo.py", "iniciar.py", "comprobar.py", "pruebas_vm.py"):
        # El interruptor del editor debe coincidir con los formularios del mismo commit.
        config = destino / "scripts/replica" if fisica and nombre == "ajustes_ensayo.py" else CONFIG
        shutil.copyfile(config / nombre, destino / nombre)


def ensayar(docker, fuente, version, django="4.2.11", fisica=False):
    """Usar una base y volúmenes nuevos para cada versión, incluso al repetir el ensayo."""
    variantes = {("3.8", "4.2.11"): "py38", ("3.12", "4.2.11"): "py312",
                 ("3.12", "5.2.20"): "django52"}
    entorno = dict(os.environ, CLAVE_ENSAYO=secrets.token_urlsafe(36), FUENTE_ENSAYO=fuente.as_posix(),
                   VARIANTE=variantes[version, django])
    prefijo = "rm78-" if fisica else "rm76-"
    compose = docker + ["compose", "-p", prefijo + secrets.token_hex(5), "-f", str(CONFIG / "compose.yaml")]
    if fisica:
        compose.extend(["-f", str(CONFIG / "fisica.yaml")])

    def ejecutar(*args, obligatorio=True, capturar=False):
        return subprocess.run([*compose, *args], env=entorno, check=obligatorio, cwd=CONFIG,
                              stdout=subprocess.PIPE if capturar else None)

    try:
        ejecutar("up", "--build", "--wait", "--wait-timeout", "200")
        if django == "5.2.20":
            # Detectar cambios de esquema sin escribir migraciones en la copia de solo lectura.
            ejecutar("exec", "-T", "web", "python", "-m", "django", "makemigrations", "--dry-run",
                     "--check", "--noinput")
        aplicaciones = ["FISICARM"] if fisica else []
        ejecutar("exec", "-T", "web", "python", "-m", "django", "test", *aplicaciones, "pruebas_vm",
                 "cuestionario.test_regresion", "--noinput", "--testrunner=pruebas_vm.ResultadosEnsayo")
        if fisica:
            from scripts.integrar_fisica import transferir
            resumen = transferir(compose, entorno, fuente)
        informe = json.loads(ejecutar("exec", "-T", "web", "python", "comprobar.py", capturar=True).stdout)
        if not informe["python"].startswith(version + ".") or informe["django"] != django:
            raise RuntimeError("La réplica no utiliza las versiones previstas.")
        print("Python", informe["python"], "Django", informe["django"], "HTTP verificado:", len(informe["rutas"]))
        if fisica:
            salida = Path(mkdtemp(prefix="fisica78-", dir=RAIZ / ".local"))
            print("Resultados de la integración:", salida, flush=True)
            informe["fisica"] = resumen
            informe["capturas"] = capturar(fuente, salida / "web", informe.pop("paginas"))
            (salida / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
        return informe
    except subprocess.CalledProcessError:
        # Las URL de los borradores pueden contener títulos. No volcar el acceso privado al registro local.
        if not fisica:
            ejecutar("logs", "--tail", "20", "web", "proxy", obligatorio=False)
        raise
    finally:
        ejecutar("down", "--volumes", "--timeout", "8")


def capturar(fuente, destino, paginas):
    """Reproducir en Chrome las respuestas de Nginx sin abrir la red de Docker."""
    destino.mkdir()
    subprocess.run(["node", str(RAIZ / "scripts/referencia_web.cjs"), "--replica", str(destino)],
                   cwd=fuente, input=json.dumps(paginas).encode(), check=True)
    archivos = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in destino.glob("*.png")}
    if len(archivos) != 2 * (len(paginas) + 1):
        raise RuntimeError("Faltan capturas de las páginas o del aviso de cookies.")
    return archivos


def comparar(docker, fuente, comparar_django=False):
    # Cambiar un eje por ensayo. Las claves también identifican las carpetas de capturas.
    if comparar_django:
        variantes = {"4.2.11": ("3.12", "4.2.11"), "5.2.20": ("3.12", "5.2.20")}
    else:
        variantes = {"3.8": ("3.8", "4.2.11"), "3.12": ("3.12", "4.2.11")}
    prefijo = "comparacion77-" if comparar_django else "comparacion76-"
    salida = Path(mkdtemp(prefix=prefijo, dir=RAIZ / ".local"))
    print("Resultados locales:", salida, flush=True)
    informes = {}
    for version, (python, django) in variantes.items():
        informe = ensayar(docker, fuente, python, django)
        # El HTML sintético solo viaja en memoria. Guardar las huellas y las capturas.
        informe["capturas"] = capturar(fuente, salida / version, informe.pop("paginas"))
        informes[version] = informe
    antes, despues = informes.values()
    diferencias = []
    if comparar_django and antes["python"] != despues["python"]:
        diferencias.append("Python")
    for grupo in ("rutas", "capturas", "pruebas"):
        for clave in sorted(antes[grupo].keys() | despues[grupo].keys()):
            if antes[grupo].get(clave) != despues[grupo].get(clave):
                diferencias.append(f"{grupo} {clave}")
    if antes["gunicorn"] != despues["gunicorn"]:
        diferencias.append("Gunicorn")
    (salida / "comparacion.json").write_text(json.dumps(dict(informes=informes, diferencias=diferencias),
                                                       indent=2), encoding="utf-8")
    if diferencias:
        raise RuntimeError("Revisar diferencias en " + ", ".join(diferencias))
    print("Coinciden las respuestas HTTP, las capturas y el resumen de pruebas.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_mutually_exclusive_group()
    opciones.add_argument("--python", choices=("3.8", "3.12"), default="3.8")
    opciones.add_argument("--comparar", action="store_true", help="Comparar Python 3.8 y 3.12")
    opciones.add_argument("--comparar-django", action="store_true", help="Comparar Django 4.2 y 5.2 en Python 3.12")
    opciones.add_argument("--fisica", action="store_true", help="Integrar y comprobar Física RM con Django 5.2")
    args = parser.parse_args()
    # Fijar Docker Desktop local y un nombre de proyecto exclusivo por ejecución.
    docker = ["docker", "--context", "desktop-linux"]
    endpoint = subprocess.check_output(docker + ["context", "inspect", "desktop-linux", "--format",
                                                 "{{.Endpoints.docker.Host}}"], text=True).strip()
    if endpoint != "npipe:////./pipe/dockerDesktopLinuxEngine":
        raise RuntimeError("Se requiere Docker Desktop local.")
    (RAIZ / ".local").mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="replica76-", dir=RAIZ / ".local") as carpeta:
        fuente = Path(carpeta).resolve()
        preparar(fuente, args.fisica)
        if args.fisica:
            ensayar(docker, fuente, "3.12", "5.2.20", fisica=True)
        elif args.comparar or args.comparar_django:
            comparar(docker, fuente, args.comparar_django)
        else:
            ensayar(docker, fuente, args.python)


if __name__ == "__main__":
    main()
