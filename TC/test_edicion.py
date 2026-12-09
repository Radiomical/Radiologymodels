"""Regresión de los artículos en los ocho administradores, con datos sintéticos."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from bs4 import BeautifulSoup
from ckeditor.fields import RichTextField
from django.contrib import admin
from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse

from blog.models import Post
from scripts.evaluar_editores import alta
from scripts.verificar_transferencia import sesion_otp
from Webb.respaldos import respaldar
from .conversion import instantanea
from .forms import validar_texto_tc
from .models import casotc, tcabdomen


class FormulariosArticulos(TestCase):
    def setUp(self):
        self.editor = sesion_otp()

    def test_altas_y_reapertura(self):
        modelos = campos = 0
        for modelo in admin.site._registry:
            nombres = [f.name for f in modelo._meta.fields if isinstance(f, RichTextField)]
            if not nombres:
                continue
            with self.subTest(modelo=modelo._meta.label):
                html = alta(self.editor, modelo, nombres)
                self.assertEqual(html.count('data-tiptap="tc"'), len(nombres))
                datos = {n: f"<p>Campo <strong>{i}</strong></p>" for i, n in enumerate(nombres, 1)}
                alta(self.editor, modelo, nombres, datos)
                modelos += 1
                campos += len(nombres)
        self.assertEqual((modelos, campos), (40, 165))

    def test_historico_y_relacion(self):
        categoria = tcabdomen.objects.create(title="TC")
        obj = Post.objects.create(title="Antes", clinica="<p>Original</p>", imagen1="blog/a.png")
        obj.categories.add(categoria)
        url = reverse("admin:blog_post_change", args=[obj.pk])
        respuesta = self.editor.get(url)
        self.assertContains(respuesta, "Contenido histórico protegido")
        self.assertNotContains(respuesta, "ckeditor.js")
        self.assertNotContains(respuesta, "tiptap.min.js")
        formulario = BeautifulSoup(respuesta.content, "html.parser")
        datos = {campo["name"]: campo.get("value", "") for campo in formulario.select("input[type=text][name]")}
        datos.update(title="Después", clinica="Cambio", editor_origen="tiptap", categories=[],
                     **{"imagen1-clear": "on"})
        self.assertEqual(self.editor.post(url, datos).status_code, 302)
        obj.refresh_from_db()
        self.assertEqual((obj.title, obj.clinica, obj.editor_origen, obj.imagen1.name),
                         ("Después", "<p>Original</p>", "historico", "blog/a.png"))
        self.assertEqual(list(obj.categories.all()), [categoria])
        with TemporaryDirectory() as carpeta, override_settings(MEDIA_ROOT=carpeta):
            Path(carpeta, "blog").mkdir()
            Path(carpeta, "blog/a.png").write_bytes(b"ejemplo")
            self.assertEqual(instantanea(obj)["relaciones"], {"categories": [categoria.pk]})

    def test_archivos_adicionales_y_copia_privada(self):
        with TemporaryDirectory() as temporal, patch("Webb.respaldos.MAX_ARCHIVOS", 5):
            raiz = Path(temporal)
            privada = raiz / "privada"
            with override_settings(MEDIA_ROOT=raiz / "media", RESPALDOS_ARTICULOS=privada):
                (raiz / "media").mkdir()
                (raiz / "media/extra.jpg").write_bytes(b"abc")
                (raiz / "media/extra.mp4").write_bytes(b"video de ensayo")
                obj = casotc.objects.create(title="Caso", imagen6="extra.jpg", video2="extra.mp4")
                archivos = instantanea(obj)["archivos"]
                self.assertEqual(set(archivos), {"imagen6", "video2"})
                self.assertFalse(privada.exists())
                respaldar(obj, archivos)
                respaldar(obj, archivos, solo_verificar=True)
                self.assertEqual(len(list(privada.iterdir())), 1)
                copia = privada / archivos["video2"]["privado"]
                self.assertEqual(copia.read_bytes(), b"video de ensayo")
                copia.write_bytes(b"alterado")
                with self.assertRaises(ValidationError):
                    respaldar(obj, archivos, solo_verificar=True)
                with override_settings(RESPALDOS_ARTICULOS=raiz / "media"):
                    with self.assertRaises(ValidationError):
                        respaldar(obj, archivos)

    def test_estilos_y_contenido_activo(self):
        self.assertEqual(validar_texto_tc('<span style="color: rgb(41, 128, 185);">A</span>'),
                         '<span style="color:#2980b9">A</span>')
        for estilo in ("color:#2980b9;background:url(x)", "font-size:0px", "position:absolute"):
            with self.assertRaises(ValidationError):
                validar_texto_tc(f'<span style="{estilo}">A</span>')
        url = reverse("admin:blog_post_add")
        respuesta = self.editor.post(url, {"title": "Ensayo", "clinica": '<img src="x"/>'})
        self.assertIn("clinica", respuesta.context["adminform"].form.errors)
        self.assertFalse(Post.objects.exists())
