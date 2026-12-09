"""Transferir los borradores a la réplica local sin montar su base ni sus medios en Docker."""
import json
import logging
import os
from pathlib import Path
import sqlite3
import subprocess
from contextlib import closing
from tempfile import TemporaryDirectory
from unittest.mock import patch

import django


def transferir(compose, entorno, fuente):
    """Comparar la lectura local con la importada y enviar las vistas a Chrome por memoria."""
    os.environ["DJANGO_SETTINGS_MODULE"] = "Webb.settings_test"
    django.setup()
    from django.conf import settings
    from django.db import connection
    from FISICARM.models import Capitulo
    from FISICARM.transferencia.exportador import exportar
    from FISICARM.transferencia.lector import exigir
    from FISICARM.transferencia.manifiesto import huella
    from scripts.verificar_transferencia import inventario, vistas

    logging.getLogger("django.request").setLevel(logging.ERROR)
    raiz = Path(settings.BASE_DIR)
    sqlite = raiz / ".local/radiologymodels.sqlite3"
    medios = raiz / "MediaPrivada"
    inicial = huella(sqlite.read_bytes()), inventario(medios)
    connection.ensure_connection()
    db = connection.connection
    exigir(connection.vendor == "sqlite" and db.execute("PRAGMA database_list").fetchall() == [(0, "main", "")],
           "Solo se permite trabajar sobre SQLite en memoria.")
    try:
        with closing(sqlite3.connect(sqlite.as_uri() + "?mode=ro", uri=True)) as origen:
            origen.backup(db)
        with TemporaryDirectory() as carpeta, patch(
                "FISICARM.transferencia.exportador.carpeta_privada", return_value=Path(carpeta)):
            paquete, _ = exportar(list(Capitulo.objects.values_list("pk", flat=True)))
            originales = vistas()
            # El ZIP viaja por stdin binario. Docker solo recibe los registros seleccionados.
            resultado = subprocess.run([*compose, "exec", "-T", "web", "python", "comprobar_fisica.py"],
                                       env=entorno, input=paquete.read_bytes(), stdout=subprocess.PIPE, check=True)
            datos = json.loads(resultado.stdout)
            for nombre, grupo in zip(("articulos", "figuras"), originales):
                esperado = {str(uid): valor for uid, valor in grupo.items()}
                exigir(datos.pop(nombre) == json.loads(json.dumps(esperado)), f"Diferencias en {nombre}.")
            navegador = subprocess.run(["node", str(raiz / "scripts/lectura_fisica.cjs")], cwd=fuente,
                                       input=json.dumps(datos.pop("privado")).encode(), stdout=subprocess.PIPE,
                                       check=True)
            datos["navegador"] = json.loads(navegador.stdout)
            print("Física RM:", datos, flush=True)
            return datos
    finally:
        connection.close()
        exigir(inicial == (huella(sqlite.read_bytes()), inventario(medios)), "El origen ha cambiado.")
