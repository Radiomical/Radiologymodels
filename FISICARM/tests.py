from bs4 import BeautifulSoup
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from RM.models import fisicarm


class PortadaTests(SimpleTestCase):
    """SimpleTestCase impide que la portada dependa de consultas a la base de datos."""

    def test_portada_publica_con_navegacion(self):
        url = reverse("fisicarm:inicio")
        self.assertEqual(url, "/fisica-rm/")
        respuesta = self.client.get(url)
        self.assertContains(respuesta, "<h1>Física RM</h1>", html=True)
        self.assertContains(respuesta, f'<a href="{url}" aria-current="page">Física RM</a>', html=True)
        self.assertContains(respuesta, "Biblioteca de fundamentos")
        self.assertContains(respuesta, "Laboratorio virtual")

    def test_biblioteca_propia_sin_desvios_a_articulos(self):
        respuesta = self.client.get(reverse("fisicarm:inicio"))
        pagina = BeautifulSoup(respuesta.content, "html.parser")
        # Artículos sigue en el menú general. Solo evaluamos el contenido de Física RM.
        self.assertIsNotNone(pagina.select_one("main #capitulos"))
        self.assertFalse(pagina.select('main a[href^="/indice"], main a[href^="/rm/"]'))


class CompatibilidadRMTests(TestCase):
    def test_entrada_anterior_conserva_su_url_y_enlaza_la_portada(self):
        # Usamos un registro sintético para comprobar también el enlace histórico directo.
        entrada = fisicarm.objects.create(title="Entrada de física de prueba")
        url = f"/rm/fisica/{entrada.pk}/"
        self.assertEqual(reverse("RM:fisicarm", args=[entrada.pk]), url)
        respuesta = self.client.get(url)
        self.assertContains(respuesta, entrada.title)
        # Comprobamos solo el enlace compartido. El artículo histórico contiene
        # encabezados mal cerrados que impiden analizar toda la página con html=True.
        self.assertContains(respuesta, '<a href="/fisica-rm/">Física RM</a>', count=1)
