"""En Docker local, retirar los paquetes solo en una imagen derivada y desechable."""
import os
from pathlib import Path
import secrets
import shutil
import subprocess
from tempfile import TemporaryDirectory

from scripts.replicar_vm import CONFIG, RAIZ, preparar


def preparar_ensayo(fuente):
    preparar(fuente, fisica=True)
    # El commit en revisión aún no existe. Superponer solo los archivos de este bloque.
    for app in ("TC", "blog", "cuestionario", "RM", "placa", "medicina", "MAS", "AVANCE"):
        rutas = [RAIZ / app / nombre for nombre in ("models.py", "admin.py")]
        rutas.extend((RAIZ / app / "migrations").glob("*_origen_editor.py"))
        for ruta in rutas:
            shutil.copyfile(ruta, fuente / ruta.relative_to(RAIZ))
    for nombre in ("Webb/origen.py", "Webb/edicion.py", "Webb/respaldos.py", "Webb/settings_local.py",
                   "TC/conversion.py", "TC/forms.py", "TC/tests.py", "TC/test_conversion.py",
                   "TC/test_edicion.py", "scripts/evaluar_editores.py", "FISICARM/lectura.py", "static/fisicarm/editor/tiptap.min.js"):
        shutil.copyfile(RAIZ / nombre, fuente / nombre)
    # Solo la copia temporal tiene un módulo con el nombre que esperan las migraciones.
    (fuente / "ckeditor").mkdir()
    (fuente / "ckeditor/__init__.py").touch()
    shutil.copyfile(CONFIG / "campo_historico.py", fuente / "ckeditor/fields.py")
    shutil.copyfile(CONFIG / "ajustes_sin_editor.py", fuente / "ajustes_sin_editor.py")


def main():
    docker = ["docker", "--context", "desktop-linux"]
    endpoint = subprocess.check_output(docker + ["context", "inspect", "desktop-linux", "--format",
                                                 "{{.Endpoints.docker.Host}}"], text=True).strip()
    if endpoint != "npipe:////./pipe/dockerDesktopLinuxEngine":
        raise RuntimeError("Solo se admite Docker Desktop local.")
    subprocess.run(docker + ["build", "--network=none", "-t", "radiologymodels-ensayo:sin-editor",
                             "-f", "Dockerfile.sin-editor", "."], cwd=CONFIG, check=True)
    with TemporaryDirectory(prefix="sin-editor-", dir=RAIZ / ".local") as carpeta:
        fuente = Path(carpeta).resolve()
        preparar_ensayo(fuente)
        entorno = dict(os.environ, CLAVE_ENSAYO=secrets.token_urlsafe(36), FUENTE_ENSAYO=fuente.as_posix())
        compose = docker + ["compose", "-p", "rm7836-" + secrets.token_hex(5),
                            "-f", "compose.yaml", "-f", "fisica.yaml", "-f", "sin_editor.yaml"]

        def ejecutar(*args):
            subprocess.run([*compose, *args], env=entorno, check=True, cwd=CONFIG)

        def django(*args):
            ejecutar("exec", "-T", "web", "python", "-m", "django", *args)

        try:
            ejecutar("up", "--no-build", "--wait", "--wait-timeout", "200")
            django("makemigrations", "--dry-run", "--check", "--noinput")
            django("shell", "-c", """
from importlib.metadata import distributions
from pathlib import Path
from django.conf import settings
from django.contrib.staticfiles import finders
import django
assert not {'django-ckeditor', 'django-js-asset'} & {d.name.lower() for d in distributions()}
assert 'ckeditor' not in settings.INSTALLED_APPS
assert not finders.find('ckeditor/ckeditor/ckeditor.js')
assert not list(Path(settings.STATIC_ROOT).rglob('*ckeditor*'))
assert (Path(settings.STATIC_ROOT) / 'fisicarm/editor/tiptap.min.js').is_file()
print('Django', django.get_version(), 'sin paquetes ni estáticos de CKEditor.')
""")
            django("test", "TC", "FISICARM", "pruebas_vm", "cuestionario.test_regresion", "--noinput",
                   "--testrunner=pruebas_vm.ResultadosEnsayo")
        finally:
            # Proyecto de nombre aleatorio, sin puertos ni conexiones a Azure.
            ejecutar("down", "--volumes", "--remove-orphans")


if __name__ == "__main__":
    main()
