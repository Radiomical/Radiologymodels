"""Compatibilidad de las altas de placa desde la versión anterior."""
from django.db import migrations

from Webb.migracion_origen_v1 import cambiar

MODELOS = ('caso_placa', 'caso_placa_abdomen', 'caso_placa_musculo', 'signo_placa', 'tecnica')


def aplicar(apps, schema_editor):
    cambiar(apps, schema_editor, "placa", MODELOS, activar=True)


def revertir(apps, schema_editor):
    cambiar(apps, schema_editor, "placa", MODELOS, activar=False)


class Migration(migrations.Migration):
    dependencies = [("placa", "0010_origen_editor")]
    operations = [migrations.RunPython(aplicar, revertir)]
