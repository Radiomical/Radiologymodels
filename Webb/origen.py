"""Procedencia explícita. Los registros existentes y las importaciones quedan protegidos."""
from django.db import models


class EntradaConOrigen(models.Model):
    editor_origen = models.CharField(
        "Origen", max_length=20, editable=False, default="historico",
        choices=[("historico", "Histórico"), ("tiptap", "Tiptap")],
    )

    class Meta:
        abstract = True
