"""Compatibilidad de las altas de MAS desde la versión anterior."""
from django.db import migrations

from Webb.migracion_origen_v1 import cambiar

MODELOS = ('model_intervencion', 'model_sesiones', 'model_telemando')


def aplicar(apps, schema_editor):
    cambiar(apps, schema_editor, "MAS", MODELOS, activar=True)


def revertir(apps, schema_editor):
    cambiar(apps, schema_editor, "MAS", MODELOS, activar=False)


class Migration(migrations.Migration):
    dependencies = [("MAS", "0008_origen_editor")]
    operations = [migrations.RunPython(aplicar, revertir)]
