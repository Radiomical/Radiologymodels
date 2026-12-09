"""Comprobar las dos interfaces del traductor sin enviar consultas por la red."""
from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase

from .views import translate_query


class TraduccionTests(SimpleTestCase):
    def test_cliente_previo(self):
        class Anterior:
            def __init__(self, **opciones):
                pass

            def translate(self, texto, src, dest):
                return SimpleNamespace(text="respuesta previa")

        with patch("BUSCADORRX.views.Translator", Anterior):
            self.assertEqual(translate_query("prueba sintética externa"), "respuesta previa")

    def test_cliente_asincrono_y_cierre(self):
        eventos = []

        class Actual:
            def __init__(self, **opciones):
                pass

            async def __aenter__(self):
                return self

            async def __aexit__(self, *error):
                eventos.append("cerrado")

            async def translate(self, texto, src, dest):
                eventos.append((texto, src, dest))
                return SimpleNamespace(text="  respuesta actual  ")

        with patch("BUSCADORRX.views.Translator", Actual):
            self.assertEqual(translate_query("prueba sintética externa"), "respuesta actual")
        self.assertEqual(eventos, [("prueba sintética externa", "auto", "en"), "cerrado"])
