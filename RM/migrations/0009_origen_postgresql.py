"""Compatibilidad de las altas de RM desde la versión anterior."""
from django.db import migrations

from Webb.migracion_origen_v1 import cambiar

MODELOS = ('casorm', 'fisicarm', 'rmabdomen', 'rmneuro', 'rmotros', 'rmtorax', 'signosrm')


def aplicar(apps, schema_editor):
    cambiar(apps, schema_editor, "RM", MODELOS, activar=True)


def revertir(apps, schema_editor):
    cambiar(apps, schema_editor, "RM", MODELOS, activar=False)


class Migration(migrations.Migration):
    dependencies = [("RM", "0008_origen_editor")]
    operations = [migrations.RunPython(aplicar, revertir)]
