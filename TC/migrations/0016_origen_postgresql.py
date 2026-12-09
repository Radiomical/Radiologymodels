"""Compatibilidad de las altas de TC desde la versión anterior."""
from django.db import migrations

from Webb.migracion_origen_v1 import cambiar

MODELOS = ('casotc', 'fisicatc', 'signostc', 'tcabdomen', 'tcneuro', 'tcotros', 'tctorax')


def aplicar(apps, schema_editor):
    cambiar(apps, schema_editor, "TC", MODELOS, activar=True)


def revertir(apps, schema_editor):
    cambiar(apps, schema_editor, "TC", MODELOS, activar=False)


class Migration(migrations.Migration):
    dependencies = [("TC", "0015_origen_editor")]
    operations = [migrations.RunPython(aplicar, revertir)]
