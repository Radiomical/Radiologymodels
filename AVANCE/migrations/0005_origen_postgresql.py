"""Compatibilidad de las altas de AVANCE desde la versión anterior."""
from django.db import migrations

from Webb.migracion_origen_v1 import cambiar

MODELOS = ('entrada_ia', 'entrada_neuro', 'escrito_pensamiento', 'frase_pensamiento', 'herramienta_ia', 'noticia_ia', 'noticia_neuro', 'proyecto_ia')


def aplicar(apps, schema_editor):
    cambiar(apps, schema_editor, "AVANCE", MODELOS, activar=True)


def revertir(apps, schema_editor):
    cambiar(apps, schema_editor, "AVANCE", MODELOS, activar=False)


class Migration(migrations.Migration):
    dependencies = [("AVANCE", "0004_origen_editor")]
    operations = [migrations.RunPython(aplicar, revertir)]
