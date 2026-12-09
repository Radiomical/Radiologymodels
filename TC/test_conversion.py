"""Operaciones completas a través de Admin y OTP, sin tocar las entradas locales."""
import base64
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from scripts.verificar_transferencia import sesion_otp
from .models import RespaldoFisicaTC, fisicatc


class ConversionTC(TestCase):
    def setUp(self):
        self.editor = sesion_otp()
        self.original = '<h3>Uno</h3>\r\n<p><span style="color:#2980b9">Texto</span></p>'
        self.segundo = '<p><a href="https://example.org/">Fuente</a></p>'
        self.obj = fisicatc.objects.create(title="TC", title2="A", title3="B",
                                          contenido2=self.original, contenido3=self.segundo)
        self.url = reverse("admin:tc_revisar_conversion", args=[self.obj.pk])
        self.editar = reverse("admin:TC_fisicatc_change", args=[self.obj.pk])

    def revision(self):
        pagina = self.editor.get(self.url)
        self.assertEqual(pagina.status_code, 200)
        return {"revision": pagina.context["revision"], "confirmar": "si"}

    def confirmar(self):
        self.assertRedirects(self.editor.post(self.url, self.revision()), self.editar)
        self.obj.refresh_from_db()

    def test_comparacion_y_vuelta(self):
        version = self.editor.get(self.editar).context["version_tc"]
        pagina = self.editor.get(self.url)
        self.assertContains(pagina, "color:#2980b9")
        self.assertContains(pagina, "<h4>Uno</h4>")
        self.assertFalse(RespaldoFisicaTC.objects.exists())
        self.confirmar()
        self.assertEqual(self.obj.contenido2, '<h4>Uno</h4><p><span style="color:#2980b9">Texto</span></p>')
        self.assertEqual(self.obj.contenido3, self.segundo)
        self.assertEqual(self.obj.editor_origen, "tiptap")
        self.assertEqual(self.editor.post(self.editar, {"version_tc": version}).status_code, 409)
        self.obj.title = "Título posterior"
        self.obj.contenido3 = "<p>Texto posterior</p>"
        self.obj.save()
        self.confirmar()
        self.assertEqual(self.obj.title, "Título posterior")
        self.assertEqual(self.obj.editor_origen, "historico")
        self.assertEqual((self.obj.contenido2, self.obj.contenido3), (self.original, self.segundo))
        self.assertEqual(RespaldoFisicaTC.objects.get(operacion="restaurar").datos["campos"]["contenido3"],
                         "<p>Texto posterior</p>")

    def test_firma_confirmacion_y_conflicto(self):
        datos = self.revision()
        for post in ({"revision": datos["revision"]}, {"revision": "falsa", "confirmar": "si"}):
            self.assertEqual(self.editor.post(self.url, post).status_code, 409)
        self.obj.contenido3 = "<p>Otro cambio</p>"
        self.obj.save()
        self.assertEqual(self.editor.post(self.url, datos).status_code, 409)
        self.assertFalse(RespaldoFisicaTC.objects.exists())

    def test_fallo_revierte_copia_y_entrada(self):
        datos = self.revision()
        with patch("TC.admin.fisicatcAdmin.log_change", side_effect=RuntimeError("fallo simulado")):
            with self.assertRaises(RuntimeError):
                self.editor.post(self.url, datos)
        self.obj.refresh_from_db()
        self.assertEqual(self.obj.contenido2, self.original)
        self.assertEqual(self.obj.editor_origen, "historico")
        self.assertFalse(RespaldoFisicaTC.objects.exists())

    def test_archivo_y_huella(self):
        with TemporaryDirectory() as carpeta, override_settings(MEDIA_ROOT=carpeta):
            recurso = Path(carpeta) / "ensayo.png"
            self.obj.imagen1 = recurso.name
            self.obj.save()
            self.assertEqual(self.editor.get(self.url).status_code, 409)
            recurso.write_bytes(b"primera")
            previa = self.revision()
            recurso.write_bytes(b"segunda")
            self.assertEqual(self.editor.post(self.url, previa).status_code, 409)
            self.confirmar()
            copia = RespaldoFisicaTC.objects.get()
            self.assertEqual(base64.b64decode(copia.datos["archivos"]["imagen1"]["base64"]), b"segunda")
            recurso.write_bytes(b"tercera")
            self.assertEqual(self.editor.get(self.url).status_code, 409)
            recurso.write_bytes(b"segunda")
            copia.datos["campos"]["contenido2"] = "alterado"
            copia.save()
            self.assertEqual(self.editor.get(self.url).status_code, 409)

    def test_no_hay_conversion_parcial(self):
        for html in ('<script>alert(1)</script>', '<img src="x">', '<a href="javascript:x">a</a>',
                     '<span style="display:none">secreto</span>', '<p onclick="x">X</p>'):
            self.obj.contenido3 = html
            self.obj.save()
            pagina = self.editor.get(self.url)
            self.assertEqual(pagina.status_code, 409)
            self.assertNotContains(pagina, html, status_code=409)
        self.assertFalse(RespaldoFisicaTC.objects.exists())

    def test_acceso(self):
        self.assertEqual(Client().get(self.url).status_code, 302)
        with override_settings(TC_TIPTAP_LOCAL=False):
            self.assertEqual(self.editor.get(self.url).status_code, 404)
        usuario = get_user_model().objects.get(pk=self.editor.session["_auth_user_id"])
        sin_otp = Client()
        sin_otp.force_login(usuario)
        self.assertEqual(sin_otp.get(self.url).status_code, 302)
        usuario.is_superuser = False
        usuario.save()
        self.assertEqual(self.editor.get(self.url).status_code, 403)

    def test_vacio_y_repeticion(self):
        self.obj.contenido3 = None
        self.obj.save()
        datos = self.revision()
        self.assertEqual(self.editor.post(self.url, datos).status_code, 302)
        self.assertEqual(self.editor.post(self.url, datos).status_code, 409)
        self.confirmar()
        self.assertIsNone(self.obj.contenido3)
        self.assertEqual(self.obj.contenido2, self.original)
