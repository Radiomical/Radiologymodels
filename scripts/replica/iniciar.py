"""Arrancar Gunicorn únicamente después de verificar el destino desechable."""
import os
from pathlib import Path

import django
from django.core.management import call_command
from django.db import connection
from PIL import Image

django.setup()
with connection.cursor() as cursor:
    cursor.execute("SELECT current_database(), current_user, current_setting('server_version_num')")
    nombre, usuario, version = cursor.fetchone()
    if (nombre, usuario, version) != ("ensayo", "ensayo", "180006"):
        raise RuntimeError("Destino de PostgreSQL inesperado.")
    print("PostgreSQL 18.6 verificado.")
call_command("migrate", interactive=False, verbosity=0)
call_command("migrate", check_unapplied=True, interactive=False, verbosity=0)
call_command("collectstatic", interactive=False, verbosity=0)
from AVANCE.models import Escrito_Pensamiento

Escrito_Pensamiento.objects.get_or_create(title="Entrada de ensayo", imagen="ensayo.png")
Image.new("RGB", (20, 20), "navy").save(Path("/recursos/Media/ensayo.png"))
connection.close()
os.execvp("gunicorn", ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1",
                       "--timeout", "60", "Webb.wsgi:application"])
