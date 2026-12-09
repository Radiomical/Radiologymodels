"""Pruebas de simulación con ZIP y datos privados de ensayo, sin usar la web real."""

import json
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from uuid import uuid4
from zipfile import ZipFile

from django.core.files.storage import FileSystemStorage
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from PIL import Image

from .models import BaseTransferencia, BloqueContenido, Capitulo, Experimento
from .transferencia.exportador import exportar
from .transferencia.manifiesto import CAMPOS, cerrar_manifiesto, codificar, guardar, huella
from .transferencia.simulacion import simular


class SimulacionTests(TestCase):
    def setUp(self):
        temporal = TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.raiz = Path(temporal.name)
        figura = self.raiz / "fisicarm" / "imagen.png"
        figura.parent.mkdir()
        Image.new("RGB", (4, 4), "orange").save(figura)
        self.figura = figura
        campo = BloqueContenido._meta.get_field("imagen")
        cambio = patch.object(campo, "storage", FileSystemStorage(self.raiz))
        cambio.start()
        self.addCleanup(cambio.stop)

        self.a = Capitulo.objects.create(titulo="Uno", slug="uno")
        self.b = Capitulo.objects.create(titulo="Dos", slug="dos")
        self.eco = Experimento.objects.get(modulo="eco")
        for cap in (self.a, self.b):
            cap.bloques.create(orden=10, tipo="experimento", experimento=self.eco)
        self.a.bloques.create(orden=20, tipo="imagen", imagen="fisicarm/imagen.png")
        self.texto = self.a.bloques.create(orden=30, tipo="texto", contenido="<p>Texto</p>")
        with patch("FISICARM.transferencia.exportador.carpeta_privada", return_value=self.raiz):
            self.zip, self.indice = exportar([self.a.pk])
        self.otro = self.raiz / "otro.zip"

    def archivos(self):
        return {p: huella(p.read_bytes()) for p in self.raiz.rglob("*") if p.is_file()}

    def modificar(self, editar):
        """Recalcular las huellas para que una incoherencia semántica supere la prueba de bytes."""
        with ZipFile(self.zip) as original, ZipFile(self.otro, "w") as nuevo:
            tablas = {g: json.loads(original.read(g + ".json")) for g in CAMPOS}
            editar(tablas)
            imagenes = [guardar(nuevo, n, original.read(n)) for n in original.namelist()
                        if n.startswith("imagenes/")]
            cerrar_manifiesto(nuevo, tablas, imagenes)
        return self.otro

    def alterar_zip(self, editar):
        with ZipFile(self.zip) as original:
            datos = {n: original.read(n) for n in original.namelist()}
        editar(datos)
        with ZipFile(self.otro, "w") as nuevo:
            for nombre, contenido in datos.items():
                nuevo.writestr(nombre, contenido)
        return self.otro

    def rechazado(self, ruta):
        antes = self.archivos()
        with self.assertNumQueries(0), self.assertRaises(CommandError):
            call_command("importar_fisicarm", str(ruta), "--simular", stdout=StringIO())
        self.assertEqual(self.archivos(), antes)

    def test_coincidencias_solo_select_y_sin_escrituras(self):
        antes = self.archivos()
        salida = StringIO()
        with CaptureQueriesContext(connection) as consultas:
            call_command("importar_fisicarm", str(self.zip), "--simular", "--detalle", stdout=salida)
        self.assertTrue(consultas)
        self.assertTrue(all(q["sql"].lstrip().upper().startswith("SELECT") for q in consultas))
        self.assertIn("bloques | altas: 0 | coincidencias: 3", salida.getvalue())
        self.assertIn(str(self.texto.uuid), salida.getvalue())
        self.assertEqual(self.archivos(), antes)

    def test_altas_reutilizan_la_ficha_de_migracion(self):
        self.a.delete()
        informe, avisos = simular(self.zip)
        self.assertEqual(len(informe["capitulos"]["altas"]), 1)
        self.assertEqual(len(informe["bloques"]["altas"]), 3)
        self.assertEqual(len(informe["experimentos"]["coincidencias"]), 1)
        self.assertEqual(avisos, [])
        self.assertFalse(Capitulo.objects.filter(slug="uno").exists())

    def test_visibilidad_separada_y_bloques_ausentes_se_conservan(self):
        Capitulo.objects.filter(pk=self.a.pk).update(estado="publicado")
        Experimento.objects.filter(pk=self.eco.pk).update(publicado=not self.eco.publicado)
        self.a.bloques.create(orden=40, tipo="texto", contenido="<p>Extra</p>")
        informe, avisos = simular(self.zip)
        self.assertEqual(sum(len(g["coincidencias"]) for g in informe.values()), 5)
        self.assertIn("conservarían: 1", avisos[0])

    def test_ficha_compartida_y_conflicto_sin_base(self):
        Experimento.objects.filter(pk=self.eco.pk).update(descripcion="Edición de destino")
        salida = StringIO()
        with self.assertRaisesMessage(CommandError, "Conflictos: 1"):
            call_command("importar_fisicarm", str(self.zip), "--simular", stdout=salida)
        self.assertIn("sin base común (descripcion)", salida.getvalue())
        self.assertIn("dos, fuera de la selección", salida.getvalue())
        self.eco.refresh_from_db()
        self.assertEqual(self.eco.descripcion, "Edición de destino")

    def test_distingue_cambio_de_edicion_concurrente_con_base_de_ensayo(self):
        ruta = self.modificar(lambda t: t["capitulos"][0].update(titulo="Nueva versión"))
        BaseTransferencia.objects.create(
            grupo="capitulos", uuid=self.a.uuid, operacion=uuid4(),
            huella=self.indice["registros"]["capitulos"][str(self.a.uuid)],
        )
        informe, _ = simular(ruta)
        self.assertEqual(informe["capitulos"]["cambios"], [(str(self.a.uuid), "titulo")])
        Capitulo.objects.filter(pk=self.a.pk).update(titulo="Cambio independiente")
        informe, _ = simular(ruta)
        self.assertIn("destino modificado", informe["capitulos"]["conflictos"][0][1])

    def test_colisiones_de_slug_modulo_y_posicion_con_otros_uuid(self):
        for grupo, editar, motivo in (
            ("capitulos", lambda t: t["capitulos"][0].update(slug="dos"), "slug"),
            ("experimentos", lambda t: t["experimentos"][0].update(modulo="relajacion"), "modulo"),
            ("bloques", lambda t: t["bloques"][2].update(uuid=str(uuid4())), "posición"),
        ):
            with self.subTest(motivo=motivo):
                informe, _ = simular(self.modificar(editar))
                self.assertIn(motivo, informe[grupo]["conflictos"][0][1])

    def test_figura_del_destino_danada_se_informa_sin_reponerla(self):
        self.figura.write_bytes(b"danada")
        informe, _ = simular(self.zip)
        self.assertIn("figura de destino", informe["bloques"]["conflictos"][0][1])
        self.assertEqual(self.figura.read_bytes(), b"danada")

    def test_rechaza_relaciones_html_y_campos_aunque_se_recalculen_huellas(self):
        casos = {
            "UUID repetido": lambda t: t["bloques"].append(t["bloques"][0]),
            "posición": lambda t: t["bloques"][1].update(orden=10),
            "capítulo": lambda t: t["bloques"][0].update(capitulo=str(uuid4())),
            "experimento": lambda t: t["experimentos"].clear(),
            "imagen": lambda t: t["bloques"][1].update(imagen="../figura.png"),
            "HTML": lambda t: t["bloques"][2].update(contenido="<script>1</script>"),
            "atributo": lambda t: t["bloques"][2].update(contenido='<p onclick="x">a</p>'),
            "módulo": lambda t: t["experimentos"][0].update(modulo="../otro.js"),
            "publicación": lambda t: t["capitulos"][0].update(estado="publicado"),
            "orden booleano": lambda t: t["capitulos"][0].update(orden=True),
        }
        for motivo, editar in casos.items():
            with self.subTest(motivo=motivo):
                self.rechazado(self.modificar(editar))
        with patch("FISICARM.transferencia.lector.resolver", return_value=None):
            self.rechazado(self.zip)

    def test_rechaza_entradas_ausentes_alteradas_o_inseguras(self):
        for editar in (lambda d: d.pop("bloques.json"),
                       lambda d: d.pop(next(n for n in d if n.startswith("imagenes/"))),
                       lambda d: d.update({"../fuera": b"x"}),
                       lambda d: d.update({"__main__.py": b"x"}),
                       lambda d: d.update({"capitulos.json": b"[]"}),
                       lambda d: d.update({"manifiesto.json": b'{"a":1,"a":1}'})):
            self.rechazado(self.alterar_zip(editar))
        for cambio in ({"version": 2}, {"registros": {}}, {"archivos": []}):
            self.rechazado(self.alterar_zip(lambda d: d.update({
                "manifiesto.json": codificar({**self.indice, **cambio})
            })))
        self.otro.write_bytes(b"ZIP truncado")
        self.rechazado(self.otro)

    def test_separador_del_word_no_equivale_a_un_parrafo_vacio(self):
        ruta = self.modificar(lambda t: t["bloques"][2].update(contenido="<p><hr/></p>"))
        informe, _ = simular(ruta)
        self.assertIn("sin base común", informe["bloques"]["conflictos"][0][1])
        self.rechazado(self.modificar(lambda t: t["bloques"][2].update(contenido="<p> </p>")))

    def test_aplicacion_exige_revision(self):
        with self.assertRaisesMessage(CommandError, "Falta el código"):
            call_command("importar_fisicarm", str(self.zip), "--aplicar")
