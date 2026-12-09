"""Ensayar 7.9 en tres proyectos Docker independientes. Sin rutas ni credenciales de producción."""
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
from tempfile import TemporaryDirectory, mkdtemp
from time import monotonic

from scripts.replicar_vm import CONFIG, RAIZ, REVISION, capturar, preparar


DOCKER = ["docker", "--context", "desktop-linux"]


def exigir(condicion, mensaje):
    if not condicion:
        raise RuntimeError(mensaje)


def version(fuente, moderna):
    """Extraer las revisiones de Git sin montar el directorio de trabajo en el servidor."""
    preparar(fuente, fisica=moderna)
    shutil.copyfile(CONFIG / "recuperacion.py", fuente / "recuperacion.py")
    if moderna:
        (fuente / "ckeditor").mkdir()
        (fuente / "ckeditor/__init__.py").touch()
        shutil.copyfile(fuente / "scripts/replica/campo_historico.py", fuente / "ckeditor/fields.py")
        shutil.copyfile(fuente / "scripts/replica/ajustes_sin_editor.py", fuente / "ajustes_sin_editor.py")
    return sha256(b"".join(p.relative_to(fuente).as_posix().encode() + sha256(p.read_bytes()).digest()
                           for p in sorted(fuente.rglob("*")) if p.is_file())).hexdigest()


@contextmanager
def proyecto(fuente, moderna):
    """Cada fase recibe una base vacía, una red interna y volúmenes exclusivos."""
    entorno = dict(os.environ, CLAVE_ENSAYO=secrets.token_urlsafe(36),
                   FUENTE_ENSAYO=fuente.as_posix(), VARIANTE="py38")
    compose = DOCKER + ["compose", "-p", "rm79-" + secrets.token_hex(6)]
    for fichero in (["compose.yaml", "recuperacion.yaml"] +
                    (["fisica.yaml", "sin_editor.yaml"] if moderna else [])):
        compose.extend(["-f", str(CONFIG / fichero)])

    def ejecutar(*args, entrada=None, leer=False):
        return subprocess.run([*compose, *args], env=entorno, check=True, input=entrada, cwd=CONFIG,
                              stdout=subprocess.PIPE if leer else None).stdout

    try:
        ejecutar("up", "--no-build", "--wait", "--wait-timeout", "90", "db")
        yield ejecutar, compose, entorno
    finally:
        ejecutar("down", "--volumes", "--timeout", "8")


def ejecutar_etapa(nombre, fuente, destino, copia=None):
    inicio = monotonic()
    moderna = nombre == "actualizada"
    print("Inicio:", nombre, flush=True)
    codigo = version(fuente, moderna)
    with proyecto(fuente, moderna) as (ejecutar, compose, entorno):
        web = ["exec", "-T", "web", "python"]
        auxiliar = ["run", "--rm", "--no-deps", "-T", "web", "python", "recuperacion.py"]
        if copia:
            # pg_restore recibe una base nueva. No se eliminan tablas ni se deshacen migraciones.
            for clave in ("db", "archivos"):
                exigir(sha256(copia[clave]).hexdigest() == copia["huellas"][clave], "Copia alterada.")
            ejecutar("exec", "-T", "db", "pg_restore", "--single-transaction", "--exit-on-error",
                     "--no-owner", "--no-privileges", "-U", "ensayo", "-d", "ensayo", entrada=copia["db"])
            ejecutar(*auxiliar, "medios" if moderna else "restaurar", entrada=copia["archivos"])
        ejecutar("up", "--no-build", "--wait", "--wait-timeout", "240")
        estado = json.loads(ejecutar(*web, "recuperacion.py", "inventario" if copia else "sembrar", leer=True))
        if copia:
            exigir(estado["Media"] == copia["estado"]["Media"], "Los medios no coinciden.")
            if not moderna:
                exigir(estado == copia["estado"], "No coinciden datos, secuencias o archivos recuperados.")
        pruebas = ["TC", "FISICARM"] if moderna else []
        ejecutar(*web, "-m", "django", "test", *pruebas, "pruebas_vm", "cuestionario.test_regresion",
                 "--noinput", "--testrunner=pruebas_vm.ResultadosEnsayo")
        if moderna:
            from scripts.integrar_fisica import transferir
            fisica = transferir(compose, entorno, fuente)
        informe = json.loads(ejecutar(*web, "comprobar.py", leer=True))
        exigir(informe["django"] == ("5.2.20" if moderna else "4.2.11")
               and informe["python"].startswith("3.12." if moderna else "3.8."), "Entorno equivocado.")
        informe["codigo"] = codigo
        informe["capturas"] = capturar(fuente, destino / nombre, informe.pop("paginas"))
        informe["inventario"] = {k: len(estado[k]) for k in ("Media", "static", "tablas")}
        informe["inventario"]["filas"] = sum(f[0] for f in estado["tablas"].values())
        if not copia:
            # Cerrar los escritores antes de tomar las dos partes del mismo punto de recuperación.
            ejecutar("stop", "proxy", "web")
            db = ejecutar("exec", "-T", "db", "pg_dump", "-Fc", "-U", "ensayo", "-d", "ensayo", leer=True)
            archivos = ejecutar(*auxiliar, "copiar", leer=True)
            exigir(db.startswith(b"PGDMP") and archivos.startswith(b"PK"), "Copia incompleta.")
            informe["huellas"] = {"db": sha256(db).hexdigest(), "archivos": sha256(archivos).hexdigest()}
            copia = dict(db=db, archivos=archivos, huellas=informe["huellas"], estado=estado)
        elif moderna:
            informe["fisica"] = fisica
            antes = json.loads(ejecutar(*web, "recuperacion.py", "inventario", leer=True))
            fallo = json.loads(ejecutar(*web, "recuperacion.py", "fallo", leer=True))
            cambios = {k for k in antes["tablas"] if antes["tablas"][k] != fallo["tablas"][k]}
            exigir(cambios == {"TC_fisicatc"} and antes["Media"]["control79.png"] != fallo["Media"]["control79.png"],
                   "No se detectó el fallo esperado.")
            informe["fallo_detectado"] = True
        print(nombre, informe["inventario"], "HTTP", len(informe["rutas"]), flush=True)
    informe["segundos"] = round(monotonic() - inicio, 1)
    return informe, copia


def informe_visual(destino, informe):
    """Enlazar únicamente capturas públicas sintéticas y cifras de la transferencia."""
    from django.template import Context, Engine

    plantilla = Engine().from_string((CONFIG / "informe_recuperacion.html").read_text(encoding="utf8"))
    etapas = [(nombre, informe[nombre]) for nombre in ("anterior", "actualizada", "recuperada")]
    html = plantilla.render(Context({**informe, "etapas": etapas}, use_l10n=False))
    (destino / "index.html").write_text(html, encoding="utf8")


def main():
    endpoint = subprocess.check_output(DOCKER + ["context", "inspect", "desktop-linux", "--format",
                                                 "{{.Endpoints.docker.Host}}"], text=True).strip()
    exigir(endpoint == "npipe:////./pipe/dockerDesktopLinuxEngine", "Solo se permite Docker Desktop local.")
    destino = Path(mkdtemp(prefix="recuperacion79-", dir=RAIZ / ".local"))
    print("Resultados:", destino, flush=True)
    subprocess.run(DOCKER + ["build", "--network=none", "-t", "radiologymodels-ensayo:sin-editor",
                             "-f", "Dockerfile.sin-editor", "."], cwd=CONFIG, check=True)
    informe = {"referencia": REVISION, "candidata": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=RAIZ, text=True).strip()}
    def etapa(nombre, copia=None):
        with TemporaryDirectory(dir=destino) as carpeta:
            return ejecutar_etapa(nombre, Path(carpeta).resolve(), destino, copia)

    informe["anterior"], copia = etapa("anterior")
    try:
        informe["actualizada"], _ = etapa("actualizada", copia)
    finally:
        # Si una validación de la candidata falla antes del fallo simulado, intentar
        # igualmente la vuelta atrás y propagar el error. Nunca declarar éxito parcial.
        informe["recuperada"], _ = etapa("recuperada", copia)
        for clave in ("codigo", "python", "django", "gunicorn", "rutas", "capturas", "pruebas", "inventario"):
            exigir(informe["anterior"][clave] == informe["recuperada"][clave], "Diferencia al recuperar " + clave)
    (destino / "informe.json").write_text(json.dumps(informe, indent=2), encoding="utf8")
    informe_visual(destino, informe)
    print("Recuperación verificada. Coinciden código, entorno, PostgreSQL, archivos, HTTP y capturas.")


if __name__ == "__main__":
    main()
