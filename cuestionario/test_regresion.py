"""Regresión de la web histórica antes de actualizar Django. Solo datos sintéticos."""

from datetime import timedelta
from io import BytesIO
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from django_otp.oath import totp
from django_otp.plugins.otp_totp.models import TOTPDevice
from PIL import Image
from requests import Timeout

from MAS.models import model_intervencion, model_sesiones, model_telemando
from RM.models import fisicarm
from TC.models import fisicatc, tcabdomen
from blog.models import Post
from medicina.models import medicina, medicina_anatomia
from placa.models import caso_placa, caso_placa_abdomen, caso_placa_musculo, tecnica

from .models import Categoriaresultadosbusqueda, Resultadosbusquedas


class ArticulosTests(TestCase):
    def test_articulos_historicos(self):
        # La URL y el contenido deben mantenerse aunque se reorganice el menú.
        for modelo, ruta in (
            (fisicarm, "RM:fisicarm"), (fisicatc, "TC:fisicatc"),
            (model_intervencion, "MAS:intervencion"), (model_telemando, "MAS:telemando"),
            (model_sesiones, "MAS:sesion"), (medicina, "medicina:medicina"),
            (medicina_anatomia, "medicina:anatomia"), (caso_placa, "placa:caso_placa"),
            (caso_placa_abdomen, "placa:caso_placa_abdomen"),
            (caso_placa_musculo, "placa:caso_placa_musculo"), (tecnica, "placa:tecnica_placa"),
        ):
            with self.subTest(ruta=ruta):
                entrada = modelo.objects.create(title=f"Ensayo {modelo.__name__}")
                respuesta = self.client.get(reverse(ruta, args=[entrada.pk]))
                self.assertContains(respuesta, entrada.title)
                self.assertEqual(respuesta.context["posts"].pk, entrada.pk)

    def test_busqueda_de_casos_y_paginacion(self):
        for i in range(11):
            # La señal post_save crea la categoría, igual que al guardar en Admin.
            Resultadosbusquedas.objects.create(title=f"Prueba {i}", imagen1="blog/sintetica.png")
        self.assertEqual(Categoriaresultadosbusqueda.objects.count(), 11)
        # No se presupone el orden de filas entre motores.
        for pagina, cantidad in [(1, 10), (2, 1)]:
            respuesta = self.client.get("/resultadosbusqueda/", {"cuestt": "prueba", "page": pagina})
            self.assertEqual(len(respuesta.context["categorias"]), cantidad)
            self.assertContains(respuesta, "Prueba ", count=cantidad)
        self.assertTemplateUsed(self.client.get("/resultadosbusqueda/", {"cuestt": "ausente"}),
                                "buscador.html")


class BuscadorRXTests(TestCase):
    def test_consulta_vacia(self):
        self.assertRedirects(self.client.get("/resultadosbuscadorrx/", {"cuestt": "  "}), "/buscadorrx/")

    @patch("BUSCADORRX.views.Translator", side_effect=Timeout)
    @patch("BUSCADORRX.views.requests.get", side_effect=Timeout)
    def test_sin_traductores_conserva_resultados_locales(self, peticion, traductor):
        entrada = Post.objects.create(title="Término sintético")
        Post.objects.create(title="Término futuro", published=timezone.now() + timedelta(days=2))
        respuesta = self.client.get("/resultadosbuscadorrx/", {"cuestt": "TERMINO"})
        self.assertContains(respuesta, reverse("blog:blog", args=[entrada.pk]))
        self.assertNotContains(respuesta, "Término futuro")
        self.assertContains(respuesta, "Traducción no disponible")
        traductor.assert_called_once()
        peticion.assert_called_once()

    @patch("BUSCADORRX.views.radiopaedia_articles")
    @patch("BUSCADORRX.views.search_source")
    def test_glosario_y_paginacion_externa(self, buscar, radiopaedia):
        # Los tres proveedores se sustituyen antes de crear los hilos de consulta.
        buscar.side_effect = lambda nombre, url, *_: {"name": nombre, "url": url, "items": []}
        radiopaedia.return_value = {"name": "Radiopaedia", "url": "https://radiopaedia.org/",
                                    "has_next": True, "items": [{"title": "Referencia de prueba",
                                                                  "url": "https://example.org/ref"}]}
        entrada = tcabdomen.objects.create(title="Exploración del hígado")
        respuesta = self.client.get("/resultadosbuscadorrx/", {"cuestt": "hígado", "rp_page": 2})
        self.assertContains(respuesta, reverse("TC:tcabdomen", args=[entrada.pk]))
        self.assertContains(respuesta, "Referencia de prueba")
        self.assertEqual(radiopaedia.call_args.args[1:], ("liver", 2))
        self.assertEqual(buscar.call_count, 2)
        self.assertContains(respuesta, "rp_page=3")
        self.assertContains(respuesta, "rp_page=1")


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class ContactoTests(TestCase):
    def test_correo_invalido_no_se_envia(self):
        respuesta = self.client.post("/contacto/", {"email": "incorrecto", "asunto": "A", "mensaje": "B"})
        self.assertIn("email", respuesta.context["form"].errors)
        self.assertFalse(mail.outbox)

    @patch("builtins.print")
    def test_contacto_en_memoria(self, _):
        respuesta = self.client.post("/contacto/", {"email": "prueba@example.org",
                                                   "asunto": "Ensayo", "mensaje": "Texto sintético"})
        self.assertTemplateUsed(respuesta, "gracias.html")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].body, "Texto sintético")


class EdicionTests(TestCase):
    def test_edicion_con_otp_y_conservacion_del_html(self):
        # Aislar la imagen del almacén editorial incluso si falla la prueba.
        with TemporaryDirectory() as carpeta, self.settings(MEDIA_ROOT=carpeta):
            self.comprobar_edicion()

    def comprobar_edicion(self):
        usuario = get_user_model().objects.create_superuser(username="prueba74", password="temporal")
        dispositivo = TOTPDevice.objects.create(user=usuario, name="Temporal")
        alta = reverse("admin:cuestionario_resultadosbusquedas_add")
        self.assertRedirects(self.client.get(alta), reverse("admin:login") + "?next=" + alta,
                             fetch_redirect_response=False)
        sin_otp = self.client.post(reverse("admin:login"), {
            "username": usuario.username, "password": "temporal", "next": alta,
        })
        self.assertEqual(sin_otp.status_code, 200)
        self.assertEqual(self.client.get(alta).status_code, 302)
        respuesta = self.client.post(reverse("admin:login"), {
            "username": usuario.username, "password": "temporal",
            "otp_device": dispositivo.persistent_id,
            "otp_token": str(totp(dispositivo.bin_key)).zfill(6), "next": alta,
        })
        self.assertRedirects(respuesta, alta)
        formulario = self.client.get(alta)
        from django.conf import settings
        if "cuestionario" in getattr(settings, "APPS_TIPTAP", ()):
            self.assertContains(formulario, "fisicarm/editor/tiptap.min.js")
            self.assertNotContains(formulario, "ckeditor.js")
        else:
            self.assertContains(formulario, "ckeditor/ckeditor/ckeditor.js")
        datos = {"title": "Caso de prueba", "subtitulo": "Ejemplo", "published_0": "2022-01-01",
                 "published_1": "12:00:00", "clinica": "<p>Texto <strong>inicial</strong></p>",
                 **{f"datosimagen{i}": str(i) for i in range(1, 5)}}
        imagen = BytesIO()
        Image.new("RGB", (16, 16), "navy").save(imagen, format="PNG")
        fichero = SimpleUploadedFile("ejemplo.png", imagen.getvalue(), content_type="image/png")
        self.assertEqual(self.client.post(alta, {**datos, "imagen1": fichero}).status_code, 302)
        caso = Resultadosbusquedas.objects.get(title=datos["title"])
        self.assertEqual(caso.clinica, datos["clinica"])
        datos["clinica"] = "<p>Edición <em>con formato</em></p>"
        editar = reverse("admin:cuestionario_resultadosbusquedas_change", args=[caso.pk])
        self.assertEqual(self.client.post(editar, datos).status_code, 302)
        caso.refresh_from_db()
        with caso.imagen1.open("rb") as guardada:
            self.assertEqual(guardada.read(), imagen.getvalue())
        detalle = self.client.get(f"/resultadosbusqueda/{caso.pk}/")
        self.assertContains(detalle, datos["clinica"])
        self.assertContains(detalle, caso.imagen1.url)
        self.assertContains(self.client.get("/resultadosbusqueda/", {"cuestt": "Caso"}), caso.imagen1.url)
        borrar = reverse("admin:cuestionario_resultadosbusquedas_delete", args=[caso.pk])
        self.assertEqual(self.client.post(borrar, {"post": "yes"}).status_code, 302)
        self.assertFalse(Resultadosbusquedas.objects.filter(pk=caso.pk).exists())
