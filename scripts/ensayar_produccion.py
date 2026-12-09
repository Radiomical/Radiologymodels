"""Ensayo local de las dependencias con el diseño v1 y datos exclusivamente sintéticos."""
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
from tempfile import TemporaryDirectory

from scripts.ensayar_sin_ckeditor import preparar_ensayo
from scripts.replicar_vm import CONFIG, RAIZ


def main():
    docker = ["docker", "--context", "desktop-linux"]
    endpoint = subprocess.check_output(docker + ["context", "inspect", "desktop-linux", "--format",
                                                 "{{.Endpoints.docker.Host}}"], text=True).strip()
    if endpoint != "npipe:////./pipe/dockerDesktopLinuxEngine":
        raise RuntimeError("Solo se admite Docker Desktop local.")
    with TemporaryDirectory(prefix="rm853-", dir=RAIZ / ".local") as carpeta:
        fuente = Path(carpeta).resolve()
        preparar_ensayo(fuente)
        # Ensayar la propuesta aún sin commit, sin copiar secretos ni ajustes de producción.
        for nombre in ("BUSCADORRX/views.py", "BUSCADORRX/test_traduccion.py", "FISICARM/tests.py",
                       "cuestionario/test_regresion.py", "scripts/verificar_transferencia.py"):
            shutil.copyfile(RAIZ / nombre, fuente / nombre)
        entorno = dict(os.environ, CLAVE_ENSAYO=secrets.token_urlsafe(36), FUENTE_ENSAYO=fuente.as_posix())
        compose = docker + ["compose", "-p", "rm853-" + secrets.token_hex(5),
                            "-f", "compose.yaml", "-f", "fisica.yaml", "-f", "produccion.yaml"]

        def ejecutar(*args, capturar=False):
            return subprocess.run([*compose, *args], env=entorno, check=True, cwd=CONFIG,
                                  stdout=subprocess.PIPE if capturar else None).stdout

        def python(*args, **opciones):
            return ejecutar("exec", "-T", "web", "python", *args, **opciones)

        try:
            ejecutar("up", "--pull", "never", "--no-build", "--wait", "--wait-timeout", "130")
            python("-m", "pip", "check")
            python("-m", "django", "check")
            python("-m", "django", "makemigrations", "--dry-run", "--check", "--noinput")
            python("-m", "django", "shell", "-c", """
from django.apps import apps
from django.conf import settings
from django.contrib.staticfiles import finders
from importlib.metadata import distributions
from inspect import iscoroutinefunction
from googletrans import Translator
assert iscoroutinefunction(Translator.translate)
assert not {'django-ckeditor', 'django-js-asset'} & {d.name.lower() for d in distributions()}
assert 'ckeditor' not in settings.INSTALLED_APPS and not finders.find('ckeditor/ckeditor/ckeditor.js')
assert finders.find('fisicarm/editor/tiptap.min.js')
print("Aplicaciones cargadas:", ", ".join(sorted(a.name for a in apps.get_app_configs())))
""")
            # pruebas_vm hereda la batería de cuestionario.tests con la imagen requerida por el diseño v1.
            python("-m", "django", "test", "AVANCE", "BUSCADORRX", "FISICARM", "MAS", "RM", "TC",
                   "algoritmos", "blog", "medicina", "placa", "pruebas_vm", "cuestionario.test_regresion",
                   "--noinput", "--testrunner=pruebas_vm.ResultadosEnsayo")
            informe = json.loads(python("comprobar.py", capturar=True))
            print({k: informe[k] for k in ("python", "django", "gunicorn", "pruebas")})
            print("Respuestas HTTP comprobadas:", len(informe["rutas"]))
        except subprocess.CalledProcessError:
            ejecutar("logs", "--tail", "28", "web")
            raise
        finally:
            ejecutar("down", "--volumes", "--remove-orphans")


if __name__ == "__main__":
    main()
