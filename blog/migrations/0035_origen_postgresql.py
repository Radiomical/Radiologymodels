"""Compatibilidad de las altas de blog desde la versión anterior."""
from django.db import migrations

from Webb.migracion_origen_v1 import cambiar

MODELOS = ('caso', 'fisica', 'musculo', 'otros', 'pediatria', 'post')


def aplicar(apps, schema_editor):
    cambiar(apps, schema_editor, "blog", MODELOS, activar=True)


def revertir(apps, schema_editor):
    cambiar(apps, schema_editor, "blog", MODELOS, activar=False)


class Migration(migrations.Migration):
    dependencies = [("blog", "0034_origen_editor")]
    operations = [migrations.RunPython(aplicar, revertir)]
