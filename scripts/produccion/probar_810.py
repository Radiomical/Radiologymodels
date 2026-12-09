"""Prueba Linux aislada. El intercambio es real. Solo se simulan servicios y peticiones."""
import os
import io
import json
from zipfile import ZipFile
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from produccion import transicion_810 as t
from produccion.revisar_810 import conexiones, huella
from copiar_web_vm import INVENTARIO
import inventario_configuracion as config


class TrasladoTests(unittest.TestCase):
    def setUp(self):
        self.assertEqual(os.listdir("/sys/class/net"), ["lo"])
        temporal = TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        home = Path(temporal.name)
        web = home / "webpage"
        for d in ("static", "Webb", "templates", "Media"):
            (web / d).mkdir(parents=True)
        (web / "static/a.css").write_bytes(b"css")
        (web / "Media/a.png").write_bytes(b"imagen")
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(web)
        self.rutas = dict(BASE=home, VIEJO=web / "Media", NUEVO=home / "Media",
                          UNIDAD=home / "operacion.conf", PERFIL=home / "operacion_rm.py")
        for nombre, valor in self.rutas.items():
            cambio = patch.object(t, nombre, valor)
            cambio.start()
            self.addCleanup(cambio.stop)
        for nombre in ("nueva.conf", "anterior.conf"):
            (home / nombre).write_text("alias " + str(t.VIEJO) + "/;")
        t.UNIDAD.write_bytes(("ReadWritePaths=" + str(t.VIEJO) + "\r\n").encode())
        t.PERFIL.write_text("from Webb.settings_archivos import *\n")
        for p in (t.UNIDAD, t.PERFIL, home / "nueva.conf", home / "anterior.conf"):
            p.chmod(0o644)
        entorno = patch.dict(os.environ, HOME=str(home))
        entorno.start()
        self.addCleanup(entorno.stop)
        for nombre, efecto in (("inventario", lambda ruta: [1, "", None]), ("web", None),
                               ("ejecutar", None), ("recargar", None),
                               ("mover", lambda volver: t.intercambio(t.VIEJO, t.NUEVO, volver))):
            cambio = patch.object(t, nombre, side_effect=efecto)
            cambio.start()
            self.addCleanup(cambio.stop)

    def test_intercambio_copia_y_vuelta(self):
        inicial = (t.VIEJO / "a.png").stat().st_ino
        with patch.object(t, "comprobar"):
            t.trasladar()
            self.assertTrue(t.VIEJO.is_symlink())
            self.assertEqual((t.NUEVO / "a.png").stat().st_ino, inicial)
            contexto = {}
            exec(INVENTARIO, contexto)
            self.assertIn("Media/a.png", contexto["antes"])
            (t.NUEVO / "trampa").symlink_to("/tmp")
            with self.assertRaises(RuntimeError):
                exec(INVENTARIO, {})
            (t.NUEVO / "trampa").unlink()
            t.trasladar(True)
            self.assertFalse(os.path.lexists(t.NUEVO))
            self.assertEqual((t.VIEJO / "a.png").stat().st_ino, inicial)

    def test_retorno_por_error(self):
        with patch.object(t, "comprobar", side_effect=[RuntimeError("simulado"), None]):
            with self.assertRaisesRegex(RuntimeError, "simulado"):
                t.trasladar()
        self.assertFalse(os.path.lexists(t.NUEVO))
        self.assertEqual((t.VIEJO / "a.png").read_bytes(), b"imagen")
        self.assertEqual(len(t.cambios(False)), 4)

    def test_huella_coteja_nombre_contenido_y_enlaces(self):
        archivo = t.VIEJO / "a.png"
        anterior = huella(t.VIEJO)
        t.intercambio(t.VIEJO, t.NUEVO, False)
        self.assertEqual(huella(t.NUEVO), anterior)
        archivo.write_bytes(b"cambio")
        self.assertNotEqual(huella(t.NUEVO), anterior)
        archivo.write_bytes(b"imagen")
        archivo.rename(t.NUEVO / "b.png")
        self.assertNotEqual(huella(t.NUEVO), anterior)
        archivo.symlink_to("/tmp")
        with self.assertRaises(RuntimeError):
            huella(t.NUEVO)

    def test_socket_residual_sin_escucha(self):
        # La coincidencia del nombre ha de ser completa, no por prefijo.
        salida = "u_str LISTEN 0 64 /run/gunicorn.sock.extra 1 * 0\nu_str LISTEN 0 64 /run/gunicorn-rm/web.sock 2 * 0"
        with patch("produccion.revisar_810.leer", side_effect=[salida, "0\n", "42\n"]), \
                patch.object(Path, "is_socket", return_value=True), patch("builtins.print") as imprimir:
            conexiones()
            imprimir.assert_any_call("/run/gunicorn.sock", "archivo socket", True, "escuchas", 0)
            imprimir.assert_any_call("/run/gunicorn-rm/web.sock", "archivo socket", True, "escuchas", 1)
            imprimir.assert_any_call("gunicorn", "tiene proceso", False)

    def test_destino_ocupado(self):
        t.NUEVO.mkdir()
        with self.assertRaises(RuntimeError):
            t.intercambio(t.VIEJO, t.NUEVO, False)
        self.assertTrue(t.NUEVO.is_dir())

    def test_inventario_admite_solo_media(self):
        def permisos():
            with patch.object(config, "ejecutar", return_value=b"active"):
                datos = config.recopilar(t.VIEJO.parent, t.BASE / "nginx")
            with ZipFile(io.BytesIO(datos)) as z:
                return json.loads(z.read("inventario/permisos.json"))
        t.intercambio(t.VIEJO, t.NUEVO, False)
        self.assertEqual(permisos()["proyecto/Media"]["enlace"], str(t.NUEVO))
        t.VIEJO.unlink()
        t.VIEJO.symlink_to(t.BASE)
        self.assertNotIn("proyecto/Media", permisos())
        with self.assertRaises(RuntimeError):
            exec(INVENTARIO, {})

    def test_fallo_al_retirar_reactiva(self):
        t.intercambio(t.VIEJO, t.NUEVO, False)
        with patch.object(t, "cambios"), patch.object(t, "comprobar"), patch.object(t, "reactivar") as volver:
            with patch.object(t, "propiedad", side_effect=["enabled", "disabled", "active"]):
                with self.assertRaises(RuntimeError):
                    t.retirar()
            volver.assert_called_once()
