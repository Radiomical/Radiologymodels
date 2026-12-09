from datetime import timedelta
from unittest.mock import patch

from bs4 import BeautifulSoup
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django_otp.oath import totp
from django_otp.plugins.otp_totp.models import TOTPDevice

from RM.models import fisicarm

from .models import BloqueContenido, Capitulo, Experimento
from .modulos import PRACTICAS, resolver


class PortadaTests(TestCase):
    """La biblioteca debe funcionar también cuando todavía no hay publicaciones."""

    def test_portada_publica_con_navegacion(self):
        url = reverse("fisicarm:inicio")
        self.assertEqual(url, "/fisica-rm/")
        respuesta = self.client.get(url)
        self.assertContains(respuesta, "<h1>Física RM</h1>", html=True)
        self.assertContains(respuesta, f'<a href="{url}" aria-current="page">Física RM</a>', html=True)
        self.assertContains(respuesta, "Biblioteca de fundamentos")
        self.assertContains(respuesta, "Aún no hay capítulos publicados")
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


class CapituloTests(TestCase):
    def test_publicacion_en_fecha_y_orden_estable(self):
        ahora = timezone.now()
        futuro = ahora + timedelta(days=1)
        Capitulo.objects.create(titulo="Borrador", slug="borrador")
        for slug, orden, fecha in (("t2", 20, ahora), ("t1", 20, ahora), ("pulso", 10, futuro)):
            Capitulo.objects.create(
                titulo=slug, slug=slug, orden=orden, estado=Capitulo.Estado.PUBLICADO,
                fecha_publicacion=fecha,
            )

        # Fijamos el reloj para verificar el instante exacto sin esperas reales.
        with patch("FISICARM.models.timezone.now", return_value=ahora):
            self.assertSequenceEqual(Capitulo.objects.publicados().values_list("slug", flat=True),
                                     ["t1", "t2"])
        with patch("FISICARM.models.timezone.now", return_value=futuro):
            self.assertSequenceEqual(Capitulo.objects.publicados().values_list("slug", flat=True),
                                     ["pulso", "t1", "t2"])


class CapituloAdminTests(TestCase):
    def setUp(self):
        # El usuario y el dispositivo solo existen en la base temporal de pruebas.
        self.usuario = get_user_model().objects.create_superuser(
            username="editor_prueba", password="solo-para-pruebas"
        )
        self.dispositivo = TOTPDevice.objects.create(user=self.usuario, name="Prueba")
        self.lista = reverse("admin:FISICARM_capitulo_changelist")

    def acceder(self):
        respuesta = self.client.post(reverse("admin:login"), {
            "username": self.usuario.username, "password": "solo-para-pruebas",
            "otp_device": self.dispositivo.persistent_id,
            "otp_token": str(totp(self.dispositivo.bin_key)).zfill(6),
            "next": self.lista,
        })
        self.assertRedirects(respuesta, self.lista)

    def test_selector_otp_tras_identificar_usuario(self):
        # Reproducir el primer envío real. La contraseña permite elegir dispositivo, no entrar.
        respuesta = self.client.post(reverse("admin:login"), {
            "username": self.usuario.username, "password": "solo-para-pruebas", "next": self.lista,
        })
        self.assertContains(respuesta, 'name="otp_device"')
        self.assertContains(respuesta, self.dispositivo.persistent_id)
        self.assertNotIn("_auth_user_id", self.client.session)
        self.acceder()

    def test_sesion_sin_segundo_factor_no_accede(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(self.lista)
        self.assertEqual(respuesta.status_code, 302)
        self.assertIn(reverse("admin:login"), respuesta.url)

    def test_lectura_privada_con_bloques_ordenados_y_contenido_seguro(self):
        cap = Capitulo.objects.create(titulo="Ejemplo", slug="ejemplo")
        cap.bloques.create(orden=20, tipo="texto", contenido="<p>Segundo</p>")
        cap.bloques.create(orden=10, tipo="epigrafe", contenido="<h2>Primero</h2>")
        cap.bloques.create(orden=30, tipo="ecuacion", contenido="<p><math><mi>T</mi></math></p>")
        cap.bloques.create(orden=40, tipo="texto", contenido="<p><script>alert(1)</script></p>")
        cap.bloques.create(orden=50, tipo="texto", contenido='<a href="javascript:alert(2)">x</a>')
        imagen = cap.bloques.create(orden=60, tipo=BloqueContenido.Tipo.IMAGEN, imagen="ejemplo.png")
        url = reverse("admin:fisicarm_leer", args=[cap.pk])
        figura = reverse("admin:fisicarm_figura", args=[imagen.uuid])
        self.assertEqual(self.client.get(url).status_code, 302)
        self.assertEqual(self.client.get(figura).status_code, 302)
        self.acceder()
        respuesta = self.client.get(url)
        self.assertContains(respuesta, figura)
        self.assertContains(respuesta, "<math><mi>T</mi></math>")
        self.assertNotContains(respuesta, "<script>alert(1)")
        self.assertNotContains(respuesta, 'href="javascript:')
        self.assertLess(respuesta.content.index(b"Primero"), respuesta.content.index(b"Segundo"))

    def test_alta_edicion_y_slug_duplicado(self):
        self.acceder()
        alta = reverse("admin:FISICARM_capitulo_add")
        datos = {
            "titulo": "Relajación", "slug": "relajacion", "orden": 10,
            "estado": "borrador", "fecha_publicacion_0": "2026-01-02",
            "fecha_publicacion_1": "12:00:00", "_save": "Guardar",
        }
        self.assertRedirects(self.client.post(alta, datos), self.lista)
        capitulo = Capitulo.objects.get()
        identificador = capitulo.uuid
        self.assertFalse(Capitulo.objects.publicados().exists())
        duplicado = self.client.post(alta, datos)
        self.assertIn("slug", duplicado.context["adminform"].form.errors)

        editar = reverse("admin:FISICARM_capitulo_change", args=[capitulo.pk])
        datos.update(titulo="Relajación magnética", estado="publicado")
        self.assertRedirects(self.client.post(editar, datos), self.lista)
        publicado = Capitulo.objects.publicados().get()
        self.assertEqual(publicado.uuid, identificador)
        self.assertEqual(publicado.titulo, datos["titulo"])

    def test_programacion_busqueda_filtro_y_reordenacion(self):
        self.acceder()
        primero = Capitulo.objects.create(titulo="Gradientes", slug="gradientes")
        segundo = Capitulo.objects.create(
            titulo="Relajación", slug="relajacion", autor="Autora de prueba", orden=20,
            estado=Capitulo.Estado.PUBLICADO, fecha_publicacion=timezone.now() + timedelta(days=1),
        )
        for consulta in ({"q": "Autora"}, {"estado__exact": "publicado"}):
            respuesta = self.client.get(self.lista, consulta)
            self.assertContains(respuesta, "Programado")
            self.assertContains(respuesta, segundo.titulo)
            self.assertNotContains(respuesta, primero.titulo)

        # Reproducimos el botón Guardar del listado para mover el segundo capítulo.
        respuesta = self.client.post(self.lista, {
            "form-TOTAL_FORMS": 2, "form-INITIAL_FORMS": 2, "_save": "Guardar",
            "form-0-id": primero.pk, "form-0-orden": 10,
            "form-1-id": segundo.pk, "form-1-orden": 5,
        })
        self.assertRedirects(respuesta, self.lista)
        self.assertSequenceEqual(Capitulo.objects.all(), [segundo, primero])

    def test_bloques_exigen_otp_permisos_y_capitulo_correcto(self):
        cap = Capitulo.objects.create(titulo="Uno", slug="uno")
        otro = Capitulo.objects.create(titulo="Dos", slug="dos")
        bloque = cap.bloques.create(orden=10, tipo="texto", contenido="<p>Hola</p>")
        url = reverse("admin:fisicarm_editar", args=[cap.pk, bloque.uuid])
        self.client.force_login(self.usuario)
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.logout()
        self.acceder()
        ajena = reverse("admin:fisicarm_editar", args=[otro.pk, bloque.uuid])
        self.assertEqual(self.client.get(ajena).status_code, 404)
        self.usuario.is_superuser = False
        self.usuario.save()
        self.assertEqual(self.client.post(url, {}).status_code, 403)

    def test_insertar_mover_y_eliminar_con_confirmacion(self):
        self.acceder()
        cap = Capitulo.objects.create(titulo="Orden", slug="orden")
        primero = cap.bloques.create(orden=10, tipo="texto", contenido="<p>Uno</p>")
        ultimo = cap.bloques.create(orden=20, tipo="texto", contenido="<p>Tres</p>")
        leer = reverse("admin:fisicarm_leer", args=[cap.pk]) + "?editar=1"
        self.assertContains(self.client.get(leer), "Insertar después")
        nuevo = reverse("admin:fisicarm_nuevo", args=[cap.pk, "texto"])
        datos = {"version": cap.actualizado.isoformat(), "posicion": 2, "contenido": "<p>Dos</p>"}
        self.assertRedirects(self.client.post(nuevo, datos), leer + "#bloque-20")
        segundo = cap.bloques.get(orden=20)
        self.assertSequenceEqual(cap.bloques.all(), [primero, segundo, ultimo])

        # Otra pestaña todavía tiene la versión anterior. No debe duplicar el alta.
        self.assertContains(self.client.post(nuevo, datos), "El capítulo ha cambiado")
        cap.refresh_from_db()
        editar = reverse("admin:fisicarm_editar", args=[cap.pk, ultimo.uuid])
        datos.update(version=cap.actualizado.isoformat(), posicion=1, contenido=ultimo.contenido)
        self.assertRedirects(self.client.post(editar, datos), leer + "#bloque-10")
        self.assertSequenceEqual(cap.bloques.all(), [ultimo, primero, segundo])

        borrar = reverse("admin:fisicarm_eliminar", args=[cap.pk, primero.uuid])
        cap.refresh_from_db()
        datos = {"version": cap.actualizado.isoformat()}
        self.assertEqual(self.client.get(borrar).status_code, 200)
        self.client.post(borrar, datos)
        self.assertEqual(cap.bloques.count(), 3)
        self.assertRedirects(self.client.post(borrar, dict(datos, confirmar="on")), leer)
        self.assertSequenceEqual(cap.bloques.values_list("orden", flat=True), [10, 20])

    def test_tiptap_conserva_formulas_y_rechaza_html_peligroso(self):
        self.acceder()
        cap = Capitulo.objects.create(titulo="Texto", slug="texto")
        formula = "<math><msub><mi>T</mi><mn>1</mn></msub></math>"
        bloque = cap.bloques.create(orden=10, tipo="texto", contenido=f"<p>{formula}</p>")
        url = reverse("admin:fisicarm_editar", args=[cap.pk, bloque.uuid])
        pagina = self.client.get(url)
        self.assertContains(pagina, "fisicarm/editor/tiptap.min.js", count=1)
        self.assertContains(pagina, 'data-tiptap="texto"')
        self.assertNotContains(pagina, "ckeditor/ckeditor/ckeditor.js")
        self.assertContains(pagina, "[[F1]]")
        datos = {"version": cap.actualizado.isoformat(), "posicion": 1}
        for html in ("<p>Sin marcador</p>", "<p>[[F1]][[F1]]</p>",
                     "<p>[[F1]]<script>alert(1)</script></p>",
                     '<p onclick="alert(1)">[[F1]]</p>',
                     '<p><a href="javascript:alert(1)">[[F1]]</a></p>',
                     '<p><a href="https://example.org/[[F1]]">enlace</a></p>'):
            with self.subTest(html=html):
                respuesta = self.client.post(url, dict(datos, contenido=html))
                self.assertIn("contenido", respuesta.context["form"].errors)
                self.assertNotContains(respuesta, "ckeditor/ckeditor/ckeditor.js")
                self.assertNotContains(respuesta, "tiptap.min.js")
        bloque.refresh_from_db()
        self.assertEqual(bloque.contenido, f"<p>{formula}</p>")
        html = '<p><strong>Tiempo</strong>&nbsp;[[F1]]</p><ul><li><a href="https://example.org/">Web</a></li></ul>'
        self.assertEqual(self.client.post(url, dict(datos, contenido=html)).status_code, 302)
        bloque.refresh_from_db()
        self.assertEqual(bloque.contenido, html.replace("[[F1]]", formula))

    def test_edicion_sin_tiptap_local_conserva_el_mathml(self):
        self.acceder()
        cap = Capitulo.objects.create(titulo="Texto", slug="sin-editor")
        formula = "<math><mi>T</mi></math>"
        bloque = cap.bloques.create(orden=10, tipo="texto", contenido=f"<p>{formula}</p>")
        url = reverse("admin:fisicarm_editar", args=[cap.pk, bloque.uuid])
        with self.settings(FISICARM_TIPTAP_LOCAL=False):
            pagina = self.client.get(url)
            self.assertNotContains(pagina, "ckeditor.js")
            self.assertNotContains(pagina, "tiptap.min.js")
            self.assertContains(pagina, "[[F1]]")
            datos = {"version": cap.actualizado.isoformat(), "posicion": 1,
                     "contenido": "<p>Texto [[F1]]</p>"}
            self.assertEqual(self.client.post(url, datos).status_code, 302)
        bloque.refresh_from_db()
        self.assertEqual(bloque.contenido, f"<p>Texto {formula}</p>")

    def test_editar_tabla_epigrafe_ecuacion_y_separador(self):
        self.acceder()
        cap = Capitulo.objects.create(titulo="Formatos", slug="formatos")
        formula = "<math><mi>x</mi></math>"
        for i, (tipo, contenido) in enumerate((
            ("tabla", f"<table><tbody><tr><td>{formula}</td></tr></tbody></table>"),
            ("epigrafe", "<h3>Un título</h3>"), ("ecuacion", f"<p>{formula}</p>"),
            ("texto", "<p><hr/></p>"),
        ), 1):
            bloque = cap.bloques.create(orden=i * 10, tipo=tipo, contenido=contenido)
            url = reverse("admin:fisicarm_editar", args=[cap.pk, bloque.uuid])
            form = self.client.get(url).context["form"]
            respuesta = self.client.post(url, {campo.name: campo.value() for campo in form})
            self.assertEqual(respuesta.status_code, 302)
            bloque.refresh_from_db()
            self.assertEqual(bloque.contenido, contenido)

    def test_tabla_nueva_solo_descarta_el_parrafo_vacio_del_cursor(self):
        self.acceder()
        cap = Capitulo.objects.create(titulo="Tabla", slug="tabla")
        url = reverse("admin:fisicarm_nuevo", args=[cap.pk, "tabla"])
        tabla = "<table><tbody><tr><td>Dato</td></tr></tbody></table>"
        datos = {"version": cap.actualizado.isoformat(), "posicion": 1}
        self.client.post(url, dict(datos, contenido=tabla + "<p>Una nota</p>"))
        self.assertFalse(cap.bloques.exists())
        self.client.post(url, dict(datos, contenido=tabla + "\n\n<p>&nbsp;</p>"))
        self.assertEqual(cap.bloques.get().contenido, tabla)

    def test_imagen_privada_y_texto_alternativo(self):
        from io import BytesIO
        from tempfile import TemporaryDirectory

        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.core.files.storage import FileSystemStorage
        from PIL import Image

        self.acceder()
        cap = Capitulo.objects.create(titulo="Figuras", slug="figuras")
        url = reverse("admin:fisicarm_nuevo", args=[cap.pk, "imagen"])
        campo = BloqueContenido._meta.get_field("imagen")
        # La imagen sintética nunca se escribe junto a las figuras del Word.
        with TemporaryDirectory() as carpeta, patch.object(campo, "storage", FileSystemStorage(carpeta)):
            png = BytesIO()
            Image.new("RGB", (4, 4)).save(png, "PNG")
            datos = {"version": cap.actualizado.isoformat(), "posicion": 1,
                     "imagen": SimpleUploadedFile("figura.png", png.getvalue())}
            self.assertEqual(self.client.post(url, datos).status_code, 302)
            bloque = cap.bloques.get()
            editar = reverse("admin:fisicarm_editar", args=[cap.pk, bloque.uuid])
            cap.refresh_from_db()
            self.assertEqual(self.client.post(editar, {
                "version": cap.actualizado.isoformat(), "posicion": 1, "texto_alternativo": "Cuadrado",
            }).status_code, 302)
            bloque.refresh_from_db()
            self.assertEqual(bloque.texto_alternativo, "Cuadrado")
            figura = self.client.get(reverse("admin:fisicarm_figura", args=[bloque.uuid]))
            self.assertEqual(b"".join(figura.streaming_content), png.getvalue())

    def test_bibliografia_reversible_con_enlace_y_sin_cambiar_uuid(self):
        self.acceder()
        cap = Capitulo.objects.create(titulo="Fuentes", slug="fuentes")
        texto = '<p>Referencia <a href="https://example.org/">Fuente</a></p>'
        bloque = cap.bloques.create(tipo="texto", orden=10, contenido=texto)
        url = reverse("admin:fisicarm_editar", args=[cap.pk, bloque.uuid])
        for marcado, esperado in ((True, "bibliografia"), (False, "texto")):
            cap.refresh_from_db()
            datos = {"version": cap.actualizado.isoformat(), "posicion": 1, "contenido": texto}
            if marcado:
                datos["bibliografia"] = "on"
            respuesta = self.client.post(url, datos, follow=True)
            actual = cap.bloques.get(uuid=bloque.uuid)
            self.assertEqual((actual.tipo, actual.contenido), (esperado, texto))
            self.assertContains(respuesta, 'class="bibliografia"', count=int(marcado))

    def test_bibliografia_admite_varias_referencias_y_rechaza_enlaces_inseguros(self):
        self.acceder()
        cap = Capitulo.objects.create(titulo="Bibliografía", slug="bibliografia")
        url = reverse("admin:fisicarm_nuevo", args=[cap.pk, "bibliografia"])
        datos = {"version": cap.actualizado.isoformat(), "posicion": 1}
        inseguro = '<p><a href="javascript:alert(1)">Enlace</a></p>'
        self.client.post(url, dict(datos, contenido=inseguro))
        self.assertFalse(cap.bloques.exists())
        texto = "<p>Una referencia</p><p>Otra referencia</p>"
        self.client.post(url, dict(datos, contenido=texto))
        self.assertEqual(cap.bloques.get().contenido, texto)

    def test_leyenda_escapada_y_formula_con_grupo_vacio_de_office(self):
        self.acceder()
        cap = Capitulo.objects.create(titulo="Fórmula", slug="formula")
        url = reverse("admin:fisicarm_nuevo", args=[cap.pk, "ecuacion"])
        datos = {"version": cap.actualizado.isoformat(), "posicion": 1,
                 "leyenda": "<script>alert(7)</script>"}
        for cuerpo in ("<mfrac><mn>2</mn></mfrac>", "<mi></mi>", "<p>Texto</p>"):
            respuesta = self.client.post(url, dict(datos, contenido=f"<p><math>{cuerpo}</math></p>"))
            self.assertIn("contenido", respuesta.context["form"].errors)
        self.assertFalse(cap.bloques.exists())
        formula = "<p><math><msub><mrow/><mi>x</mi></msub><mi>&#160;</mi></math></p>"
        respuesta = self.client.post(url, dict(datos, contenido=formula), follow=True)
        self.assertEqual(cap.bloques.get().contenido, formula)
        self.assertContains(respuesta, "&lt;script&gt;alert(7)&lt;/script&gt;")
        self.assertNotContains(respuesta, datos["leyenda"])

    def test_tabla_con_titulo_y_rechazo_de_filas_sin_celdas(self):
        self.acceder()
        cap = Capitulo.objects.create(titulo="Datos", slug="datos")
        url = reverse("admin:fisicarm_nuevo", args=[cap.pk, "tabla"])
        datos = {"version": cap.actualizado.isoformat(), "posicion": 1, "leyenda": "Resultados"}
        self.client.post(url, dict(datos, contenido="<table><tr>dato</tr></table>"))
        self.assertFalse(cap.bloques.exists())
        tabla = "<table><thead><tr><th>Valor</th></tr></thead><tbody><tr><td>1</td></tr></tbody></table>"
        respuesta = self.client.post(url, dict(datos, contenido=tabla), follow=True)
        self.assertContains(respuesta, "<figcaption>Resultados</figcaption>", html=True)
        self.assertEqual(cap.bloques.get().contenido, tabla)

    def test_jpeg_privado_con_pie_sustitucion_y_mime_real(self):
        from io import BytesIO
        from tempfile import TemporaryDirectory

        from django.core.files.storage import FileSystemStorage
        from django.core.files.uploadedfile import SimpleUploadedFile
        from PIL import Image

        self.acceder()
        cap = Capitulo.objects.create(titulo="Figura", slug="figura")
        url = reverse("admin:fisicarm_nuevo", args=[cap.pk, "imagen"])
        campo = BloqueContenido._meta.get_field("imagen")
        with TemporaryDirectory() as carpeta, patch.object(campo, "storage", FileSystemStorage(carpeta)):
            for formato in ("GIF", "PNG", "JPEG"):
                cap.refresh_from_db()
                archivo = BytesIO()
                Image.new("RGB", (6, 6), "blue").save(archivo, formato)
                datos = {"version": cap.actualizado.isoformat(), "posicion": 1,
                         "imagen": SimpleUploadedFile("nombre.png", archivo.getvalue()),
                         "leyenda": "Pie visible", "texto_alternativo": "Cuadrado azul"}
                respuesta = self.client.post(url, datos, follow=True)
                if formato == "GIF":
                    self.assertFalse(cap.bloques.exists())
                    continue
                bloque = cap.bloques.get()
                if formato == "PNG":
                    original = bloque.imagen.path
                    url = reverse("admin:fisicarm_editar", args=[cap.pk, bloque.uuid])
            self.assertContains(respuesta, "<figcaption>Pie visible</figcaption>", html=True)
            self.assertContains(respuesta, 'alt="Cuadrado azul"')
            self.assertNotEqual(original, bloque.imagen.path)
            with Image.open(original) as anterior:
                self.assertEqual(anterior.format, "PNG")
            url = reverse("admin:fisicarm_figura", args=[bloque.uuid])
            figura = self.client.get(url)
            # El cliente de Django cierra la respuesta al consumir el iterador.
            # Un segundo cierre emite request_finished de nuevo y puede cerrar
            # la conexión PostgreSQL dentro de la transacción de TestCase.
            contenido = b"".join(figura.streaming_content)
            self.assertTrue(figura.closed)
            self.assertEqual(figura["Content-Type"], "image/jpeg")
            self.assertEqual(contenido, archivo.getvalue())
            self.client.logout()
            self.assertEqual(self.client.get(url).status_code, 302)

    def test_vista_previa_exige_otp_permiso_y_no_activa_analitica(self):
        borrador = Capitulo.objects.create(titulo="Tema en revisión", slug="revision")
        futuro = Capitulo.objects.create(
            titulo="Tema futuro", slug="futuro", estado=Capitulo.Estado.PUBLICADO,
            fecha_publicacion=timezone.now() + timedelta(days=1), orden=20,
        )
        figura = borrador.bloques.create(tipo="imagen", imagen="privada.png", orden=10)
        inicio = reverse("admin:fisicarm_biblioteca")
        previa = reverse("admin:fisicarm_previa", args=[borrador.pk])
        siguiente = reverse("admin:fisicarm_previa", args=[futuro.pk])
        for url in (inicio, previa, siguiente):
            self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.usuario)
        self.assertEqual(self.client.get(previa).status_code, 302)
        self.client.logout()
        self.acceder()
        self.assertContains(self.client.get(self.lista), previa)
        self.assertContains(self.client.get(self.lista), inicio)
        biblioteca = self.client.get(inicio)
        self.assertContains(biblioteca, previa)
        self.assertContains(biblioteca, "Programado")
        respuesta = self.client.get(previa)
        self.assertContains(respuesta, "Vista previa privada")
        self.assertContains(respuesta, "Posición 1 de 2")
        self.assertContains(respuesta, siguiente)
        self.assertContains(respuesta, reverse("admin:fisicarm_figura", args=[figura.uuid]))
        self.assertNotContains(respuesta, "googletagmanager")
        self.assertNotContains(respuesta, "ckeditor.js")
        self.assertIn("no-store", respuesta["Cache-Control"])
        self.assertEqual(respuesta["Referrer-Policy"], "no-referrer")
        self.assertIn("noindex", respuesta["X-Robots-Tag"])
        # Ni siquiera una sesión de administrador amplía la selección pública.
        self.assertEqual(self.client.get(reverse("fisicarm:capitulo", args=[borrador.slug])).status_code, 404)
        self.usuario.is_superuser = False
        self.usuario.save()
        for url in (inicio, previa):
            self.assertEqual(self.client.get(url).status_code, 403)


    def test_insertar_experimento_por_nombre_y_retirarlo_sin_borrar_la_ficha(self):
        self.acceder()
        ficha = Experimento.objects.get(modulo="relajacion")
        cap = Capitulo.objects.create(titulo="Teoría", slug="teoria")
        for orden in (10, 20):
            cap.bloques.create(tipo="texto", orden=orden, contenido=f"<p>Texto {orden}</p>")
        url = reverse("admin:fisicarm_nuevo", args=[cap.pk, "experimento"])
        respuesta = self.client.get(url + "?posicion=2")
        self.assertContains(respuesta, ficha.nombre)
        # Con varias fichas, el editor debe elegir expresamente cuál insertar.
        eco = Experimento.objects.get(modulo="eco")
        self.assertContains(respuesta, eco.nombre)
        self.assertIsNone(respuesta.context["form"]["experimento"].value())
        # Reproducir también el caso de una instalación con una única ficha.
        Experimento.objects.exclude(pk=ficha.pk).delete()
        unica = self.client.get(url + "?posicion=2")
        self.assertEqual(unica.context["form"]["experimento"].value(), ficha.pk)
        datos = {"version": cap.actualizado.isoformat(), "posicion": 2, "experimento": ficha.pk}
        self.assertEqual(self.client.post(url, datos).status_code, 302)
        bloque = cap.bloques.get(orden=20)
        self.assertEqual(bloque.experimento, ficha)
        previa = self.client.get(reverse("admin:fisicarm_previa", args=[cap.pk]))
        self.assertContains(previa, "Experimento en borrador")
        self.assertContains(previa, "data-relajacion")
        self.assertContains(previa, f'id="experimento-{bloque.uuid}"')
        self.assertNotContains(previa, "Abrir en el laboratorio")
        cap.refresh_from_db()
        editar = reverse("admin:fisicarm_editar", args=[cap.pk, bloque.uuid])
        datos.update(version=cap.actualizado.isoformat(), posicion=1)
        self.assertEqual(self.client.post(editar, datos).status_code, 302)
        self.assertEqual(cap.bloques.first().uuid, bloque.uuid)
        cap.refresh_from_db()
        borrar = reverse("admin:fisicarm_eliminar", args=[cap.pk, bloque.uuid])
        self.client.post(borrar, {"version": cap.actualizado.isoformat(), "confirmar": "on"})
        self.assertEqual(cap.bloques.count(), 2)
        self.assertTrue(Experimento.objects.filter(pk=ficha.pk).exists())

    def test_no_se_inserta_un_borrador_en_un_capitulo_publicado(self):
        self.acceder()
        cap = Capitulo.objects.create(titulo="Público", slug="publico", estado="publicado")
        url = reverse("admin:fisicarm_nuevo", args=[cap.pk, "experimento"])
        ficha = Experimento.objects.get(modulo="relajacion")
        respuesta = self.client.post(url, {"version": cap.actualizado.isoformat(),
                                           "posicion": 1, "experimento": ficha.pk})
        self.assertIn("experimento", respuesta.context["form"].errors)
        self.assertFalse(cap.bloques.exists())


class LaboratorioTests(TestCase):
    def setUp(self):
        self.ficha = Experimento.objects.get(modulo="relajacion")
        self.detalle = reverse("fisicarm:experimento", args=[self.ficha.slug])
        self.catalogo = reverse("fisicarm:laboratorio")
        self.cap = Capitulo.objects.create(titulo="Pulsos", slug="pulsos", estado="publicado")
        self.lector = reverse("fisicarm:capitulo", args=[self.cap.slug])

    def insertar(self, orden=10):
        return self.cap.bloques.create(tipo="experimento", experimento=self.ficha, orden=orden)

    def test_practicas_privadas_y_carga_selectiva_en_el_laboratorio(self):
        fichas = Experimento.objects.filter(modulo__in=PRACTICAS)
        self.assertEqual(fichas.count(), 32)
        self.assertFalse(fichas.filter(publicado=True).exists())
        for ficha in fichas:
            with self.subTest(modulo=ficha.modulo):
                url = reverse("fisicarm:experimento", args=[ficha.slug])
                self.assertEqual(self.client.get(url).status_code, 404)
                self.assertNotContains(self.client.get(self.catalogo), url)
                ficha.publicado = True
                ficha.full_clean()
                ficha.save()
                self.assertContains(self.client.get(self.catalogo), url)
                pagina = self.client.get(url)
                self.assertContains(pagina, f'data-practica="{ficha.modulo}"', count=1)
                self.assertContains(pagina, resolver(ficha.modulo).script, count=1)
                self.assertContains(pagina, "fisicarm/js/experimentos/", count=1)

    def test_practicas_coexisten_y_comparten_script_sin_exponer_borradores(self):
        fichas = Experimento.objects.filter(modulo__in=PRACTICAS)
        for i, ficha in enumerate(fichas, 1):
            for orden in (2*i, 2*i+1):
                self.cap.bloques.create(tipo="experimento", experimento=ficha, orden=orden)
        self.assertNotContains(self.client.get(self.lector), "data-practica")
        fichas.update(publicado=True)
        with self.assertNumQueries(2):
            pagina = self.client.get(self.lector)
        for clave in PRACTICAS:
            self.assertContains(pagina, f'data-practica="{clave}"', count=2)
            self.assertContains(pagina, resolver(clave).script, count=1)

    def test_sin_fourier_se_ocultan_solo_los_modulos_dependientes(self):
        from pathlib import Path

        existe = Path.is_file
        with patch.object(Path, "is_file", lambda ruta: ruta.name != "fourier.js" and existe(ruta)):
            self.assertIsNone(resolver("espectro"))
            self.assertIsNone(resolver("espacio"))
            self.assertIsNone(resolver("pixel"))
            self.assertIsNone(resolver("turbo"))
            self.assertIsNone(resolver("deriva"))
            self.assertIsNotNone(resolver("corte"))

    def test_dependencias_compartidas_de_los_ajustes_y_la_perfusion(self):
        from pathlib import Path

        existe = Path.is_file
        for archivo, claves in (("ajuste.js", {"ajustet1", "ajustet2"}), ("bolo.js", {"dsc", "arterial"})):
            with self.subTest(archivo=archivo), patch.object(
                Path, "is_file", lambda ruta: ruta.name != archivo and existe(ruta)
            ):
                self.assertEqual({k for k in PRACTICAS if not resolver(k)}, claves)

    def test_eco_en_borrador_y_convivencia_con_relajacion(self):
        eco = Experimento.objects.get(modulo="eco")
        detalle = reverse("fisicarm:experimento", args=[eco.slug])
        self.assertFalse(eco.publicado)
        self.assertEqual(self.client.get(detalle).status_code, 404)
        self.assertNotContains(self.client.get(self.catalogo), detalle)
        for orden in (20, 30):
            self.cap.bloques.create(tipo="experimento", experimento=eco, orden=orden)
        self.assertNotContains(self.client.get(self.lector), "data-eco")

        for ficha in (self.ficha, eco):
            ficha.publicado = True
            ficha.save()
        self.insertar()
        self.assertContains(self.client.get(self.catalogo), detalle)
        self.assertContains(self.client.get(detalle), "data-eco")
        self.assertNotContains(self.client.get(detalle), "relajacion.js")
        with self.assertNumQueries(2):
            pagina = self.client.get(self.lector)
        self.assertContains(pagina, "data-eco", count=2)
        self.assertContains(pagina, "data-relajacion", count=1)
        for modulo in ("relajacion", "eco"):
            self.assertContains(pagina, f"experimentos/{modulo}.js", count=1)

    def test_catalogo_reutilizacion_y_carga_selectiva(self):
        self.ficha.publicado = True
        self.ficha.save()
        self.assertContains(self.client.get(self.catalogo), self.detalle)
        self.assertNotContains(self.client.get(self.catalogo), "relajacion.js")
        self.assertContains(self.client.get(self.detalle), "data-relajacion")
        self.assertNotContains(self.client.get(self.lector), "laboratorio.css")
        primero = self.insertar()
        self.insertar(20)
        with self.assertNumQueries(2):
            respuesta = self.client.get(self.lector)
        self.assertContains(respuesta, "data-relajacion", count=2)
        self.assertContains(respuesta, "experimentos/relajacion.js", count=1)
        with self.assertRaises(ProtectedError):
            self.ficha.delete()
        primero.delete()
        self.assertContains(self.client.get(self.lector), "data-relajacion", count=1)
        self.assertEqual(self.client.get(self.detalle).status_code, 200)

    def test_ficha_privada_o_modulo_desconocido_no_se_ejecuta(self):
        self.insertar()
        for publicado, clave in ((False, "relajacion"), (True, "../../otro.js")):
            Experimento.objects.filter(pk=self.ficha.pk).update(publicado=publicado, modulo=clave)
            with self.assertRaises(ValidationError):
                self.cap.full_clean()
            self.assertEqual(self.client.get(self.detalle).status_code, 404)
            self.assertNotContains(self.client.get(self.catalogo), self.ficha.nombre)
            respuesta = self.client.get(self.lector)
            self.assertNotContains(respuesta, self.ficha.nombre)
            self.assertNotContains(respuesta, "otro.js")
            self.assertNotContains(respuesta, "data-relajacion")

    def test_relacion_obligatoria_solo_para_el_tipo_experimento(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.cap.bloques.create(orden=10, tipo="experimento")
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.cap.bloques.create(orden=10, tipo="texto", experimento=self.ficha)
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.cap.bloques.create(orden=10, tipo="experimento", experimento=self.ficha, contenido="HTML")


class BibliotecaPublicaTests(TestCase):
    def setUp(self):
        self.inicio = reverse("fisicarm:inicio")
        self.ahora = timezone.now()
        self.borrador = Capitulo.objects.create(titulo="Oculto", slug="oculto", orden=5)
        self.futuro = self.publicar("futuro", 15, self.ahora + timedelta(hours=1))
        self.ultimo = self.publicar("ultimo", 30)
        self.segundo = self.publicar("beta", 10)
        self.primero = self.publicar("alfa", 10)

    def publicar(self, slug, orden, fecha=None):
        return Capitulo.objects.create(
            titulo=slug.capitalize(), slug=slug, orden=orden, estado=Capitulo.Estado.PUBLICADO,
            fecha_publicacion=fecha or self.ahora,
        )

    def enlace(self, capitulo):
        return reverse("fisicarm:capitulo", args=[capitulo.slug])

    def test_orden_y_navegacion_omiten_borradores_y_programados(self):
        visibles = [self.primero, self.segundo, self.ultimo]
        urls = [self.enlace(c) for c in visibles]
        self.assertEqual(urls[0], "/fisica-rm/capitulos/alfa/")
        with self.assertNumQueries(1):
            portada = self.client.get(self.inicio)
        pagina = BeautifulSoup(portada.content, "html.parser")
        self.assertEqual([a["href"] for a in pagina.select("#capitulos a")], urls)
        self.assertNotContains(portada, "Aún no hay capítulos publicados")
        for i, url in enumerate(urls):
            with self.assertNumQueries(2):
                respuesta = self.client.get(url)
            pagina = BeautifulSoup(respuesta.content, "html.parser")
            self.assertEqual(pagina.h1.get_text(), visibles[i].titulo)
            self.assertEqual([a["href"] for a in pagina.select("main a[rel=prev]")], urls[max(0, i-1):i])
            self.assertEqual([a["href"] for a in pagina.select("main a[rel=next]")], urls[i+1:i+2])
            self.assertContains(respuesta, self.inicio + "#capitulos")
            self.assertFalse(pagina.select('main a[href^="/rm/"], main a[href^="/indice"]'))
            for oculto in (self.borrador, self.futuro):
                self.assertNotContains(respuesta, oculto.titulo)

    def test_no_se_puede_forzar_la_vista_previa_ni_abrir_imagen_oculta(self):
        for capitulo in (self.borrador, self.futuro):
            bloque = capitulo.bloques.create(tipo="imagen", orden=10, imagen="no-visible.png")
            for url in (self.enlace(capitulo), reverse("fisicarm:figura", args=[bloque.uuid])):
                self.assertEqual(self.client.get(url, {"previa": 1, "editar": 1}).status_code, 404)
        self.assertEqual(self.client.get("/fisica-rm/capitulos/ausente/").status_code, 404)

    def test_programacion_y_retirada_protegen_tambien_el_archivo(self):
        from django.core.files.base import ContentFile

        bloque = self.futuro.bloques.create(tipo="imagen", orden=10, imagen="prueba.png")
        url = reverse("fisicarm:figura", args=[bloque.uuid])
        almacen = BloqueContenido._meta.get_field("imagen").storage
        with patch("FISICARM.models.timezone.now", return_value=self.futuro.fecha_publicacion):
            respuesta = self.client.get(self.enlace(self.futuro))
            self.assertContains(respuesta, url)
            self.assertNotContains(respuesta, reverse("admin:fisicarm_figura", args=[bloque.uuid]))
            with patch.object(almacen, "open", return_value=ContentFile(b"figura")):
                figura = self.client.get(url)
                self.assertEqual(b"".join(figura.streaming_content), b"figura")
                self.assertIn("no-store", figura["Cache-Control"])
            self.futuro.estado = Capitulo.Estado.BORRADOR
            self.futuro.save()
            self.assertEqual(self.client.get(url).status_code, 404)
            self.assertEqual(self.client.get(self.enlace(self.futuro)).status_code, 404)

    def test_enlaces_del_word_sin_paradas_vacias_ni_perdida_de_fuentes(self):
        fuente = "https://example.org/fuente"
        otra = "https://example.org/otra"
        original = (f'<p>Autor<a href="{fuente}"><em> </em></a><a href="{fuente}">Fuente</a>'
                    f' <a href="{otra}"> </a></p>')
        bloque = self.primero.bloques.create(tipo="texto", contenido=original, orden=10)
        pagina = BeautifulSoup(self.client.get(self.enlace(self.primero)).content, "html.parser")
        enlaces = pagina.select(".rm-texto a")
        self.assertEqual([(a["href"], a.get_text(strip=True)) for a in enlaces],
                         [(fuente, "Fuente"), (otra, otra)])
        bloque.refresh_from_db()
        self.assertEqual(bloque.contenido, original)

    def test_html_profundo_y_enlaces_ofuscados_se_rechazan_y_se_leen_como_texto(self):
        from .lectura import formato_seguro, validar_fragmento

        for html in ("<em>" * 1200 + "Texto" + "</em>" * 1200,
                     '<a href="jav&#x61;script:alert(1)">X</a>',
                     '<math><mi onclick="x">T</mi></math>', '<svg onload="x"/>',
                     '<!DOCTYPE p><p>Texto</p>'):
            with self.subTest(inicio=html[:40]):
                with self.assertRaises(ValidationError):
                    validar_fragmento(html)
                self.assertNotIn("<", formato_seguro(html))

    def test_lector_sanea_bloques_y_no_muestra_datos_editoriales(self):
        self.primero.fuente_editorial = "Notas internas"
        self.primero.save()
        for i, (tipo, contenido) in enumerate((
            ("epigrafe", "<h2>Principios</h2>"), ("texto", "<p><script>alert(7)</script></p>"),
            ("epigrafe", "<h2>Señal</h2>"), ("ecuacion", "<p><math><mi>T</mi></math></p>"),
        )):
            self.primero.bloques.create(tipo=tipo, contenido=contenido, orden=i * 10)
        respuesta = self.client.get(self.enlace(self.primero))
        self.assertContains(respuesta, "<math><mi>T</mi></math>")
        self.assertNotContains(respuesta, "<script>alert(7)")
        self.assertContains(respuesta, "En este capítulo")
        for dato in ("Notas internas", "ckeditor.js", "tiptap.min.js", "fisicarm/js/editor.js", "Vista previa privada"):
            self.assertNotContains(respuesta, dato)
