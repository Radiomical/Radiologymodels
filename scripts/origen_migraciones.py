"""Obtener los borradores y las huellas de sus vistas en una copia de SQLite en memoria."""
from contextlib import closing
import io
import json
import logging
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

import django


def preparar():
    os.environ["DJANGO_SETTINGS_MODULE"] = "Webb.settings_test"
    django.setup()
    from django.conf import settings
    from django.db import connection
    from FISICARM.models import Capitulo
    from FISICARM.transferencia.exportador import exportar
    from FISICARM.transferencia.lector import exigir
    from FISICARM.transferencia.manifiesto import huella
    from scripts.verificar_transferencia import inventario, vistas

    logging.disable(logging.CRITICAL)
    raiz = Path(settings.BASE_DIR)
    base = raiz / ".local/radiologymodels.sqlite3"
    medios = raiz / "MediaPrivada"
    inicial = huella(base.read_bytes()), inventario(medios)
    connection.ensure_connection()
    db = connection.connection
    exigir(connection.vendor == "sqlite" and db.execute("PRAGMA database_list").fetchall() == [(0, "main", "")],
           "Se requiere SQLite en memoria.")
    try:
        with closing(sqlite3.connect(base.as_uri() + "?mode=ro", uri=True)) as origen:
            origen.backup(db)
        exigir(not Capitulo.objects.exclude(estado="borrador").exists(), "Revisar la selección de capítulos.")
        with TemporaryDirectory(dir=raiz / ".local") as carpeta, patch(
                "FISICARM.transferencia.exportador.carpeta_privada", return_value=Path(carpeta)):
            paquete, _ = exportar(list(Capitulo.objects.values_list("pk", flat=True)))
            referencias = [{str(k): v for k, v in grupo.items()} for grupo in vistas()]
            salida = io.BytesIO()
            with ZipFile(salida, "w") as z:
                z.write(paquete, "fisica.zip")
                z.writestr("vistas.json", json.dumps(referencias))
            return salida.getvalue()
    finally:
        connection.close()
        exigir(inicial == (huella(base.read_bytes()), inventario(medios)), "El origen ha cambiado.")


if __name__ == "__main__":
    sys.stdout.buffer.write(preparar())
