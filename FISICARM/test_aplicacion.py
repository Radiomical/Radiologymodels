"""Ensayos con transacciones reales, una base de pruebas y archivos temporales."""

import json
from io import BytesIO, StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4
from zipfile import ZipFile

from django.contrib.auth import get_user_model
from django.core.files.storage import FileSystemStorage
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TransactionTestCase
from django.urls import reverse
from PIL import Image

from RM.models import fisicarm

from .models import BaseTransferencia, BloqueContenido, Capitulo, Experimento
from .transferencia import aplicacion
from .transferencia.exportador import nombre_imagen
from .transferencia.lector import cargar
from .transferencia.manifiesto import cerrar_manifiesto, guardar, huella
from .transferencia.simulacion import revisar


class AplicacionTests(TransactionTestCase):
    def setUp(self):
        # La primera prueba puede recibir el catálogo de las migraciones. Aquí
        # ensayamos el alta de una ficha ausente en la base desechable.
        Experimento.objects.filter(modulo="eco").delete()
        temporal = TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        self.privada = self.raiz / "privada"
        self.zip = self.raiz / "paquete.zip"
        campo = BloqueContenido._meta.get_field("imagen")
        for cambio in (patch.object(campo, "storage", FileSystemStorage(self.privada)),
                       patch.object(aplicacion, "carpeta_privada", return_value=self.raiz)):
            cambio.start()
            self.addCleanup(cambio.stop)

        self.cap, self.ficha, self.figura, self.vinculo = [str(uuid4()) for _ in range(4)]
        self.paquete()

    def paquete(self, titulo="Tema", color="blue", nombre="Eco"):
        """Construir datos independientes del estado de las tablas de destino."""
        imagen = BytesIO()
        Image.new("RGB", (4, 4), color).save(imagen, format="PNG")
        datos = imagen.getvalue()
        ruta = nombre_imagen(datos)
        comun = dict(capitulo=self.cap, texto_alternativo="", leyenda="", contenido="")
        tablas = {
            "capitulos": [dict(uuid=self.cap, titulo=titulo, slug="tema", orden=10,
                               autor="", resumen="", subtitulo="", fuente_editorial="")],
            "experimentos": [dict(uuid=self.ficha, nombre=nombre, slug="eco-sintetico",
                                 descripcion="", modulo="eco")],
            "bloques": [
                dict(comun, uuid=self.figura, orden=10, tipo="imagen", imagen=ruta, experimento=None),
                dict(comun, uuid=self.vinculo, orden=20, tipo="experimento",
                     imagen=None, experimento=self.ficha),
            ],
        }
        with ZipFile(self.zip, "w") as archivo:
            cerrar_manifiesto(archivo, tablas, [guardar(archivo, ruta, datos)])

    def revision(self):
        return revisar(cargar(self.zip))

    def aplicar(self):
        return aplicacion.aplicar(self.zip, self.revision().codigo)

    def estado(self):
        # Incluye el historial y los metadatos de publicación, además de los bytes privados.
        tablas = [list(m.objects.order_by("pk").values()) for m in
                  (Capitulo, Experimento, BloqueContenido, BaseTransferencia)]
        return tablas, {p: p.read_bytes() for p in self.privada.rglob("*") if p.is_file()}

    def test_comando_crea_borradores_y_confirma_las_huellas(self):
        salida = StringIO()
        call_command("importar_fisicarm", str(self.zip), "--simular", stdout=salida)
        codigo = salida.getvalue().split("Revisión: ")[1].splitlines()[0]
        call_command("importar_fisicarm", str(self.zip), "--aplicar", "--revision", codigo, stdout=salida)
        self.assertIn("Importación confirmada", salida.getvalue())
        self.assertEqual(Capitulo.objects.get(uuid=self.cap).estado, "borrador")
        self.assertFalse(Experimento.objects.get(uuid=self.ficha).publicado)
        self.assertEqual(BaseTransferencia.objects.count(), 4)
        self.assertEqual(str(BloqueContenido.objects.get(uuid=self.vinculo).experimento.uuid), self.ficha)
        self.assertFalse(any(self.revision().pendientes.values()))

    def test_segunda_aplicacion_no_reescribe_filas_archivos_ni_respaldo(self):
        anterior = fisicarm.objects.create(title="Entrada histórica de RM")
        original = fisicarm.objects.values().get(pk=anterior.pk)
        self.aplicar()
        self.assertEqual(fisicarm.objects.values().get(pk=anterior.pk), original)
        antes = self.estado()
        archivos = {p: p.read_bytes() for p in self.raiz.rglob("*") if p.is_file()}
        salida = StringIO()
        call_command("importar_fisicarm", str(self.zip), "--aplicar", "--revision",
                     self.revision().codigo, stdout=salida)
        self.assertIn("Sin cambios", salida.getvalue())
        self.assertEqual(self.estado(), antes)
        self.assertEqual({p: p.read_bytes() for p in self.raiz.rglob("*") if p.is_file()}, archivos)
        self.assertEqual(fisicarm.objects.values().get(pk=anterior.pk), original)

    def test_borradores_importados_exigen_otp_incluso_para_la_imagen(self):
        self.aplicar()
        cap = Capitulo.objects.get(uuid=self.cap)
        for ruta, argumento in (("capitulo", cap.slug), ("figura", self.figura),
                                ("experimento", "eco-sintetico")):
            url = reverse("fisicarm:" + ruta, args=[argumento])
            self.assertEqual(self.client.get(url).status_code, 404)
        # La primera ronda es anónima. En la segunda hay sesión de superusuario
        # pero falta el segundo factor, que también protege la figura por UUID.
        for con_sesion in (False, True):
            if con_sesion:
                editor = get_user_model().objects.create_superuser(username="prueba_traslado")
                self.client.force_login(editor)
            for ruta, argumento in (("previa", cap.pk), ("figura", self.figura)):
                url = reverse("admin:fisicarm_" + ruta, args=[argumento])
                respuesta = self.client.get(url)
                self.assertEqual(respuesta.status_code, 302)
                self.assertTrue(respuesta.url.startswith(reverse("admin:login")))

    def test_actualizacion_respalda_registros_y_figura_anterior_sin_borrar_extras(self):
        self.aplicar()
        cap = Capitulo.objects.get(uuid=self.cap)
        extra = cap.bloques.create(orden=90, tipo="texto", contenido="<p>Conservar</p>")
        anterior = BloqueContenido.objects.get(uuid=self.figura).imagen
        datos = Path(anterior.path).read_bytes()
        self.paquete(titulo="Actualizado", color="red")
        carpeta = self.aplicar()
        cap.refresh_from_db()
        self.assertEqual(cap.titulo, "Actualizado")
        self.assertTrue(cap.bloques.filter(pk=extra.pk).exists())
        self.assertEqual(Path(anterior.path).read_bytes(), datos)
        diario = json.loads((carpeta / "operacion.json").read_bytes())
        self.assertEqual((carpeta / diario["originales"][anterior.name]).read_bytes(), datos)
        copia = (carpeta / "registros.json").read_bytes()
        self.assertEqual(huella(copia), diario["registros_sha256"])
        self.assertIn("Tema", copia.decode())
        self.assertNotEqual(BloqueContenido.objects.get(uuid=self.figura).imagen.name, anterior.name)

    def test_zip_cambiado_invalida_revision(self):
        codigo = self.revision().codigo
        self.paquete(color="red")
        with self.assertRaisesMessage(ValueError, "Cambió el ZIP"):
            aplicacion.aplicar(self.zip, codigo)
        self.assertFalse(Capitulo.objects.exists())
        self.assertFalse(list(self.raiz.glob("respaldo-*")))

    def test_edicion_concurrente_cancela_todo(self):
        self.aplicar()
        self.paquete(titulo="Nuevo")
        codigo = self.revision().codigo
        Capitulo.objects.filter(uuid=self.cap).update(titulo="Edición concurrente")
        antes = self.estado()
        with self.assertRaisesMessage(ValueError, "Cambió el ZIP"):
            aplicacion.aplicar(self.zip, codigo)
        self.assertEqual(self.revision().conflictos, 1)
        self.assertEqual(self.estado(), antes)

    def test_no_modifica_capitulos_ni_fichas_publicados(self):
        self.aplicar()
        Capitulo.objects.filter(uuid=self.cap).update(estado="publicado")
        Experimento.objects.filter(uuid=self.ficha).update(publicado=True)
        self.paquete(titulo="Cambio", color="red", nombre="Ficha cambiada")
        antes = self.estado()
        self.assertEqual(self.revision().conflictos, 3)
        with self.assertRaisesMessage(ValueError, "conflictos"):
            self.aplicar()
        self.assertEqual(self.estado(), antes)

    def test_protege_una_ficha_usada_en_otro_capitulo_publico(self):
        self.aplicar()
        externo = Capitulo.objects.create(titulo="Otro", slug="otro", estado="publicado")
        externo.bloques.create(orden=1, tipo="experimento", experimento=Experimento.objects.get(uuid=self.ficha))
        self.paquete(nombre="Cambio compartido")
        with self.assertRaisesMessage(ValueError, "conflictos"):
            self.aplicar()

    def test_fallo_antes_de_copiar_revierte_inserciones_e_historial(self):
        antes = self.estado()
        with patch.object(aplicacion, "copiar_imagenes", side_effect=OSError("antes de copiar")):
            with self.assertRaisesMessage(CommandError, "antes de copiar"):
                call_command("importar_fisicarm", str(self.zip), "--aplicar", "--revision", self.revision().codigo)
        self.assertEqual(self.estado(), antes)
        self.assertTrue(next(self.raiz.glob("respaldo-*/operacion.json")).is_file())

    def test_fallo_tras_copiar_restauracion_y_reintento(self):
        self.aplicar()
        self.paquete(titulo="Nueva edición", color="red")
        antes = self.estado()
        copiar = aplicacion.copiar_imagenes

        def interrumpir(*args):
            copiar(*args)
            self.assertEqual(len(self.estado()[1]), 2)
            raise OSError("después de copiar")

        with patch.object(aplicacion, "copiar_imagenes", side_effect=interrumpir):
            with self.assertRaisesMessage(OSError, "después de copiar"):
                self.aplicar()
        self.assertEqual(self.estado(), antes)
        self.aplicar()
        self.assertEqual(Capitulo.objects.get(uuid=self.cap).titulo, "Nueva edición")

    def test_fallo_del_respaldo_impide_toda_escritura_editorial(self):
        antes = self.estado()
        with patch.object(aplicacion, "respaldar", side_effect=OSError("sin espacio")):
            with self.assertRaisesMessage(OSError, "sin espacio"):
                self.aplicar()
        self.assertEqual(self.estado(), antes)
