"""Pruebas con SQLite de ensayo y figuras sintéticas fuera del almacén real."""

import hashlib
import json
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from django.core.files.storage import FileSystemStorage
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from PIL import Image

from .models import BloqueContenido, Capitulo, Experimento
from .transferencia.exportador import carpeta_privada, exportar


class ExportacionTests(TestCase):
    def setUp(self):
        temporal = TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        self.salida = self.raiz / "paquetes"
        self.salida.mkdir()
        self.figura = self.raiz / "fisicarm" / "prueba.png"
        self.figura.parent.mkdir()
        Image.new("RGB", (4, 3), "teal").save(self.figura)

        campo = BloqueContenido._meta.get_field("imagen")
        for cambio in (patch.object(campo, "storage", FileSystemStorage(self.raiz)),
                       patch("FISICARM.transferencia.exportador.carpeta_privada", return_value=self.salida)):
            cambio.start()
            self.addCleanup(cambio.stop)

        self.a = Capitulo.objects.create(titulo="Relajación", slug="relajacion", orden=30)
        self.b = Capitulo.objects.create(titulo="Secuencias", slug="secuencias", orden=80)
        self.eco = Experimento.objects.get(modulo="eco")
        for cap in (self.a, self.b):
            cap.bloques.create(orden=20, tipo="experimento", experimento=self.eco)
            cap.bloques.create(orden=30, tipo="imagen", imagen="fisicarm/prueba.png",
                               texto_alternativo="Muestra", leyenda="Figura 1")
        self.formula = "<p><math><msub><mi>T</mi><mn>2</mn></msub></math></p>"
        self.texto = self.a.bloques.create(orden=10, tipo="ecuacion", contenido=self.formula)

    def test_comando_exporta_solo_lo_seleccionado(self):
        salida = StringIO()
        call_command("exportar_fisicarm", "--capitulos", str(self.a.pk), stdout=salida)
        self.assertIn("bloques: 3", salida.getvalue())
        with ZipFile(next(self.salida.glob("*.zip"))) as archivo:
            capitulos = json.loads(archivo.read("capitulos.json"))
            bloques = json.loads(archivo.read("bloques.json"))
            fichas = json.loads(archivo.read("experimentos.json"))
            self.assertEqual([c["uuid"] for c in capitulos], [str(self.a.uuid)])
            self.assertNotIn("estado", capitulos[0])
            self.assertNotIn("fecha_publicacion", capitulos[0])
            self.assertNotIn("publicado", fichas[0])
            self.assertEqual([b["orden"] for b in bloques], [10, 20, 30])
            self.assertEqual(bloques[0]["contenido"], self.formula)
            self.assertEqual(bloques[2]["leyenda"], "Figura 1")
            self.assertEqual(bloques[2]["texto_alternativo"], "Muestra")
            self.assertTrue(all(b["capitulo"] == str(self.a.uuid) for b in bloques))
            self.assertTrue(all("id" not in r and "pk" not in r for r in capitulos + bloques + fichas))

    def test_compartidos_integridad_y_repeticion(self):
        primero, indice = exportar([self.b.pk, self.a.pk])
        segundo, _ = exportar([self.a.pk, self.b.pk])
        self.assertNotEqual(primero, segundo)
        self.assertEqual(primero.read_bytes(), segundo.read_bytes())
        with ZipFile(primero) as archivo:
            self.assertIsNone(archivo.testzip())
            self.assertEqual(json.loads(archivo.read("manifiesto.json")), indice)
            self.assertEqual(indice["version"], 1)
            self.assertEqual(len(archivo.namelist()), 5)
            self.assertEqual(len(indice["archivos"]), 4)
            for entrada in indice["archivos"]:
                datos = archivo.read(entrada["ruta"])
                self.assertEqual(len(datos), entrada["bytes"])
                self.assertEqual(hashlib.sha256(datos).hexdigest(), entrada["sha256"])
            self.assertEqual(list(indice["registros"]["experimentos"]), [str(self.eco.uuid)])
            bloques = json.loads(archivo.read("bloques.json"))
            vinculos = [b["capitulo"] for b in bloques if b["experimento"] == str(self.eco.uuid)]
            self.assertEqual(vinculos, [str(self.a.uuid), str(self.b.uuid)])
            figuras = [b["imagen"] for b in bloques if b["imagen"]]
            self.assertEqual(figuras[0], figuras[1])
            self.assertEqual(archivo.read(figuras[0]), self.figura.read_bytes())

    def test_huellas_editoriales_independientes_de_publicacion(self):
        _, inicial = exportar([self.a.pk])
        Experimento.objects.filter(pk=self.eco.pk).update(publicado=not self.eco.publicado)
        _, visible = exportar([self.a.pk])
        self.assertEqual(inicial, visible)
        self.texto.contenido = self.formula.replace("2", "1")
        self.texto.save()
        _, editado = exportar([self.a.pk])
        antes = inicial["registros"]["bloques"]
        despues = editado["registros"]["bloques"]
        self.assertEqual([k for k in antes if antes[k] != despues[k]], [str(self.texto.uuid)])

    def test_seleccion_invalida_no_deja_zip_parcial(self):
        for ids in ([], [0], [-1], [2**63], [self.a.pk] * 2, [self.a.pk, self.b.pk + 100]):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                exportar(ids)
        self.assertEqual(list(self.salida.iterdir()), [])

    def test_fallo_en_segundo_capitulo_conserva_exportaciones_previas(self):
        previo, _ = exportar([self.a.pk])
        original = previo.read_bytes()
        (self.raiz / "fisicarm" / "archivo.py").write_bytes(b"print(0)")
        for nombre in ("fisicarm/ausente.png", "fisicarm/../prueba.png", "/prueba.png",
                       f"fisicarm/{self.a.uuid}/prueba.png", "fisicarm/archivo.py"):
            self.b.bloques.filter(tipo="imagen").update(imagen=nombre)
            with self.subTest(nombre=nombre), self.assertRaises(CommandError):
                call_command("exportar_fisicarm", "--capitulos", str(self.a.pk), str(self.b.pk))
            self.assertEqual(list(self.salida.iterdir()), [previo])
            self.assertEqual(previo.read_bytes(), original)

    def test_jpeg_de_capitulo_y_archivo_truncado(self):
        relativa = f"fisicarm/{self.a.uuid}/figura.jpg"
        ruta = self.raiz / relativa
        ruta.parent.mkdir()
        Image.new("RGB", (64, 64), "white").save(ruta)
        self.a.bloques.filter(tipo="imagen").update(imagen=relativa)
        paquete, _ = exportar([self.a.pk])
        with ZipFile(paquete) as archivo:
            figura = json.loads(archivo.read("bloques.json"))[2]["imagen"]
            self.assertTrue(figura.endswith(".jpg"))
            self.assertEqual(archivo.read(figura), ruta.read_bytes())
        ruta.write_bytes(ruta.read_bytes()[:-10])
        with self.assertRaises(CommandError):
            call_command("exportar_fisicarm", "--capitulos", str(self.a.pk))
        self.assertEqual(list(self.salida.iterdir()), [paquete])

    def test_rechaza_html_activo_y_modulos_desconocidos(self):
        self.a.bloques.filter(pk=self.texto.pk).update(contenido="<script>1</script>")
        with self.assertRaisesMessage(ValueError, "Contenido no permitido"):
            exportar([self.a.pk])
        Experimento.objects.filter(pk=self.eco.pk).update(modulo="desconocido")
        with self.assertRaisesMessage(ValueError, "Módulo no disponible"):
            exportar([self.b.pk])
        self.assertEqual(list(self.salida.iterdir()), [])

    def test_destino_privado_y_fuera_de_estaticos(self):
        with self.settings(BASE_DIR=self.raiz):
            self.assertEqual(carpeta_privada(), self.raiz.resolve() / ".local" / "transferencias")
            with self.settings(MEDIA_ROOT=self.raiz / ".local"):
                with self.assertRaisesMessage(ValueError, "ruta pública"):
                    carpeta_privada()
