import os
from unittest.mock import Mock, patch

import requests
from django.test import TestCase
from django.urls import reverse

from AVANCE.models import entrada_IA, entrada_Neuro, Escrito_Pensamiento
from blog.models import Post
from RM.models import rmabdomen
from TC.models import tcabdomen
from scripts.audit_static import audit


class PublicationSmokeTests(TestCase):
    """Rutas reales con datos sinteticos y servicios externos simulados."""

    @classmethod
    def setUpTestData(cls):
        cls.eco = Post.objects.create(title="Articulo sintetico ECO")
        cls.tc = tcabdomen.objects.create(title="Articulo sintetico TC")
        cls.rm = rmabdomen.objects.create(title="Articulo sintetico RM")
        cls.ia = entrada_IA.objects.create(title="Articulo sintetico IA")
        cls.neuro = entrada_Neuro.objects.create(title="Articulo sintetico neuro")
        cls.pensamiento = Escrito_Pensamiento.objects.create(title="Articulo sintetico pensamiento")

    def test_main_pages_and_design_assets(self):
        paths = ["/", "/inicio/", "/indice/", "/contacto/", "/cookies/", "/muypronto/",
                 "/buscador/", "/buscadorrx/", "/resultadosbusqueda/", "/listainformepredefinido/",
                 "/categorias_avance/", "/IA_base/", "/Neuro_base/", "/Pensamiento_base/",
                 "/algoritmosdiagnosticos/", "/algoritmosdiagnosticos/TIRADS/", "/algoritmosdiagnosticos/ORADS/"]
        for path in paths:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                if path != "/cookies/":  # Aviso legal independiente, sin plantilla base.
                    self.assertContains(response, "/static/assets/css/style.css")
                    self.assertContains(response, "/static/main.js")

    def test_article_templates_with_synthetic_records(self):
        paths = [reverse("blog:blog", args=[self.eco.pk]), reverse("TC:tcabdomen", args=[self.tc.pk]),
                 reverse("RM:rmabdomen", args=[self.rm.pk]), reverse("IA_entrada", args=[self.ia.pk]),
                 reverse("Neuro_entrada", args=[self.neuro.pk]), reverse("escritos", args=[self.pensamiento.pk])]
        for path in paths:
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, "Articulo sintetico")

    def test_static_references_exist(self):
        self.assertEqual(audit()["missing"], [])

    @patch.dict(os.environ, {"RADIOLOGYMODELS_PORTAL_TOKEN": ""})
    @patch("cuestionario.views.requests.get")
    def test_portal_without_token_avoids_external_call(self, get):
        response = self.client.get("/post-radiologymodels/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["portal_no_disponible"])
        get.assert_not_called()

    @patch.dict(os.environ, {"RADIOLOGYMODELS_PORTAL_TOKEN": "test-token"})
    @patch("cuestionario.views.requests.get")
    def test_portal_uses_environment_token_and_timeout(self, get):
        get.return_value = Mock(status_code=200)
        get.return_value.json.return_value = [{"categoria": "abdomen", "titulo": "Caso sintetico", "url": "https://example.com/caso", "autor": {"username": "demo"}}]
        response = self.client.get("/post-radiologymodels/")
        self.assertContains(response, "Caso sintetico")
        self.assertEqual(get.call_args.kwargs["headers"], {"Authorization": "Token test-token"})
        self.assertEqual(get.call_args.kwargs["timeout"], 15)

    @patch.dict(os.environ, {"RADIOLOGYMODELS_PORTAL_TOKEN": "test-token"})
    @patch("cuestionario.views.requests.get", side_effect=requests.Timeout)
    def test_portal_timeout_keeps_page_available(self, get):
        response = self.client.get("/post-radiologymodels/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["portal_no_disponible"])

    def test_unknown_url_returns_404(self):
        self.assertEqual(self.client.get("/ruta-inexistente-de-prueba/").status_code, 404)
