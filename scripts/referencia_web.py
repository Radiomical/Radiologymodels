"""Generar vistas sintéticas y comprobarlas en Chrome sin iniciar un servidor."""

import json
import os
import subprocess
from pathlib import Path

import django


def preparar():
    """Todo el contenido de ensayo se descarta al terminar el proceso."""
    os.environ["DJANGO_SETTINGS_MODULE"] = "Webb.settings_test"
    django.setup()
    from django.conf import settings
    from django.core.management import call_command
    from django.db import connection
    from django.test import Client
    from django.urls import reverse
    from AVANCE.models import Escrito_Pensamiento
    from FISICARM.models import Experimento
    from RM.models import rmabdomen
    from TC.models import tcabdomen
    from blog.models import Post

    if connection.vendor != "sqlite" or connection.settings_dict["NAME"] != ":memory:":
        raise RuntimeError("Solo se permite SQLite en memoria.")
    call_command("migrate", interactive=False, verbosity=0)
    Escrito_Pensamiento.objects.create(title="Entrada de prueba")
    # Solo se publican las fichas creadas por las migraciones de esta base temporal.
    Experimento.objects.update(publicado=True)
    rutas = {
        "inicio": "/", "indice": "/indice/", "busqueda": "/buscador/", "buscadorrx": "/buscadorrx/",
        "contacto": "/contacto/", "avance": "/categorias_avance/", "ia": "/IA_base/",
        "neuro": "/Neuro_base/", "pensamiento": "/Pensamiento_base/",
        "informes": "/listainformepredefinido/", "algoritmos": "/algoritmosdiagnosticos/",
        "tirads": "/algoritmosdiagnosticos/TIRADS/", "orads": "/algoritmosdiagnosticos/ORADS/",
        "fisica": "/fisica-rm/", "laboratorio": "/fisica-rm/laboratorio/",
    }
    for clave, modelo, vista in (("eco", Post, "blog:blog"), ("tc", tcabdomen, "TC:tcabdomen"),
                                  ("rm", rmabdomen, "RM:rmabdomen")):
        articulo = modelo.objects.create(title=f"Artículo de prueba de {clave.upper()}")
        rutas[clave] = reverse(vista, args=[articulo.pk])
    cliente = Client()
    paginas = {}
    for clave, ruta in rutas.items():
        respuesta = cliente.get(ruta)
        if respuesta.status_code != 200:
            raise RuntimeError(f"{ruta} devolvió {respuesta.status_code}")
        paginas[clave] = {"ruta": ruta, "html": respuesta.content.decode("utf-8")}
    return Path(settings.BASE_DIR), paginas


if __name__ == "__main__":
    raiz, paginas = preparar()
    # El HTML viaja por stdin. No guardar tokens de formulario en el informe.
    subprocess.run(["node", "scripts/referencia_web.cjs"], cwd=raiz, check=True,
                   input=json.dumps(paginas).encode("ascii"))
