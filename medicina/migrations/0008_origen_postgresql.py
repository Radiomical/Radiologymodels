"""Compatibilidad de las altas de medicina desde la versión anterior."""
from django.db import migrations

from Webb.migracion_origen_v1 import cambiar

MODELOS = ('medicina', 'medicina_anatomia')


def aplicar(apps, schema_editor):
    cambiar(apps, schema_editor, "medicina", MODELOS, activar=True)


def revertir(apps, schema_editor):
    cambiar(apps, schema_editor, "medicina", MODELOS, activar=False)


class Migration(migrations.Migration):
    dependencies = [("medicina", "0007_origen_editor")]
    operations = [migrations.RunPython(aplicar, revertir)]
