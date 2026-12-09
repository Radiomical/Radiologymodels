"""Compatibilidad de las altas de cuestionario desde la versión anterior."""
from django.db import migrations

from Webb.migracion_origen_v1 import cambiar

MODELOS = ('informepredefinido', 'resultadosbusquedas')


def aplicar(apps, schema_editor):
    cambiar(apps, schema_editor, "cuestionario", MODELOS, activar=True)


def revertir(apps, schema_editor):
    cambiar(apps, schema_editor, "cuestionario", MODELOS, activar=False)


class Migration(migrations.Migration):
    dependencies = [("cuestionario", "0006_origen_editor")]
    operations = [migrations.RunPython(aplicar, revertir)]
