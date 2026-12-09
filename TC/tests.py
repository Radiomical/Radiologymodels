"""Regresión de los dos modos del administrador de Física TC."""
from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from scripts.verificar_transferencia import sesion_otp
from .models import fisicatc


class EdicionFisicaTC(TestCase):
    def setUp(self):
        self.editor = sesion_otp()
        self.alta = reverse("admin:TC_fisicatc_add")
        self.datos = dict(title="Prueba", subtitulo="TC", published_0="2026-12-09",
                          published_1="12:00:00", title2="Uno", title3="Dos",
                          contenido2="<p>Texto <strong>uno</strong></p>",
                          contenido3='<h4>Dos</h4><p><a href="https://example.org">Enlace</a></p>',
                          **{f"datosimagen{i}": str(i) for i in range(1, 5)})

    def test_acceso(self):
        self.assertEqual(Client().get(self.alta).status_code, 302)
        usuario = get_user_model().objects.get(pk=self.editor.session["_auth_user_id"])
        sin_otp = Client()
        sin_otp.force_login(usuario)
        self.assertEqual(sin_otp.get(self.alta).status_code, 302)
        usuario.is_superuser = False
        usuario.save()
        self.assertEqual(self.editor.post(self.alta, self.datos).status_code, 403)

    def test_alta_edicion_y_lectura(self):
        pagina = self.editor.get(self.alta)
        self.assertContains(pagina, 'data-tiptap="tc"', count=2)
        self.assertNotContains(pagina, "ckeditor.js")
        self.assertNotContains(pagina, "Gran variedad de síntomas")
        respuesta = self.editor.post(self.alta, dict(self.datos, editor_origen="historico"))
        self.assertEqual(respuesta.status_code, 302)
        obj = fisicatc.objects.get()
        self.assertEqual(obj.editor_origen, "tiptap")
        url = reverse("admin:TC_fisicatc_change", args=[obj.pk])
        self.assertContains(self.editor.get(url), 'data-tiptap="tc"', count=2)
        tabla = "<table><tbody><tr><td><p>Celda</p></td></tr></tbody></table>"
        version = self.editor.get(url).context["version_tc"]
        self.assertEqual(self.editor.post(url, dict(self.datos, contenido2=tabla, version_tc=version)).status_code, 302)
        obj.refresh_from_db()
        self.assertEqual(obj.contenido3, self.datos["contenido3"])
        publica = self.client.get(reverse("TC:fisicatc", args=[obj.pk]))
        self.assertContains(publica, tabla)
        self.assertContains(publica, obj.contenido3)
        self.assertNotContains(publica, "tiptap.min.js")

    def test_validacion(self):
        for html in ('<script>alert(1)</script>', '<img src="x"/>', '<p style="color:red">x</p>',
                     '<a href="javascript:alert(1)">x</a>', '<math/>', '<p onclick="x">x</p>'):
            with self.subTest(html=html):
                pagina = self.editor.post(self.alta, dict(self.datos, contenido3=html))
                self.assertIn("contenido3", pagina.context["adminform"].form.errors)
                self.assertContains(pagina, 'data-tiptap="tc"', count=1)
        pagina = self.editor.post(self.alta, dict(self.datos, title2="", title="<b>TC</b>"))
        self.assertEqual(set(pagina.context["adminform"].form.errors), {"title", "title2"})
        self.assertFalse(fisicatc.objects.exists())

    def test_proteccion(self):
        for origen in ("historico", "desconocido"):
            obj = fisicatc.objects.create(title="Viejo", editor_origen=origen, imagen1="TC/a.jpg",
                                         video="TC/a.mp4", contenido2='<p style="color:red">A</p>',
                                         contenido3="<script>prueba()</script>")
            url = reverse("admin:TC_fisicatc_change", args=[obj.pk])
            pagina = self.editor.get(url)
            self.assertContains(pagina, "Contenido histórico protegido")
            for cadena in ("tiptap.min.js", "ckeditor.js", "<script>prueba()", 'name="contenido2"'):
                self.assertNotContains(pagina, cadena)
            antes = (obj.contenido2, obj.contenido3, obj.published, obj.imagen1.name, obj.video.name)
            datos = dict(self.datos, version_tc=pagina.context["version_tc"], editor_origen="tiptap", **{"imagen1-clear":"on","video-clear":"on"})
            self.assertEqual(self.editor.post(url, datos).status_code, 302)
            obj.refresh_from_db()
            self.assertEqual(obj.title, "Prueba")
            self.assertEqual(obj.editor_origen, origen)
            self.assertEqual(antes, (obj.contenido2, obj.contenido3, obj.published, obj.imagen1.name, obj.video.name))

    @override_settings(TC_TIPTAP_LOCAL=False)
    def test_sin_piloto(self):
        pagina = self.editor.get(self.alta)
        self.assertNotContains(pagina, "tiptap.min.js")
        from django.conf import settings
        if "ckeditor" in settings.INSTALLED_APPS:
            self.assertContains(pagina, "ckeditor.js")
        else:
            self.assertNotContains(pagina, "ckeditor.js")
