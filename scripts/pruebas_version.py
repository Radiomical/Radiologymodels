"""Pruebas Linux con enlaces reales en /tmp y sin acceso a servicios ni a la red."""
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import gestionar_version as web


class CambioDeVersion(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        base = Path(temporal.name)
        self.enlace = base / "sitio"
        for nombre in web.SERVICIOS:
            (base / (nombre + ".conf")).touch()
        (base / "dominio").write_text("web.example")
        self.enlace.symlink_to(base / "anterior.conf")
        self.ordenes = []
        self.fallo = None
        for cambio in (patch.object(web, "BASE", base), patch.object(web, "ENLACE", self.enlace),
                       patch.object(web, "ejecutar", self.simular), patch.object(web.time, "sleep")):
            cambio.start()
            self.addCleanup(cambio.stop)

    def simular(self, *orden):
        self.ordenes.append(orden)
        version = self.enlace.resolve().stem
        if orden[0] == "curl":
            if self.fallo == "estatico" and version == "nueva" and "/static/" in orden[-1]:
                return b"HTTP/2 200\r\nX-RM-Version: anterior\r\n"
            if self.fallo == "caida":
                return b"HTTP/2 502\r\n"
            return ("HTTP/2 200\r\nX-RM-Version: " + version + "\r\n").encode()
        if version == "nueva" and self.fallo == orden[:2]:
            raise subprocess.CalledProcessError(1, orden)

    def test_solo_lectura(self):
        web.gestionar(None)
        self.assertFalse(any("reload" in o for o in self.ordenes))

    def test_ida_y_vuelta(self):
        web.gestionar("nueva")
        self.assertEqual(self.enlace.resolve().stem, "nueva")
        web.gestionar("anterior")
        self.assertEqual(self.enlace.resolve().stem, "anterior")

    def test_estatico_de_otra_version(self):
        self.fallo = "estatico"
        with self.assertRaises(ValueError):
            web.gestionar("nueva")
        self.assertEqual(self.enlace.resolve().stem, "anterior")

    def test_configuracion_o_recarga_fallida(self):
        for self.fallo in (("nginx", "-t"), ("systemctl", "reload")):
            with self.assertRaises(subprocess.CalledProcessError):
                web.gestionar("nueva")
            self.assertEqual(self.enlace.resolve().stem, "anterior")

    def test_retorno_con_web_nueva_caida(self):
        web.enlazar("nueva")
        self.fallo = "caida"
        with self.assertRaises(ValueError):
            web.gestionar("anterior")
        self.assertEqual(self.enlace.resolve().stem, "anterior")

    def test_retorno_con_configuracion_nueva_invalida(self):
        web.enlazar("nueva")
        self.fallo = ("nginx", "-t")
        web.gestionar("anterior")
        self.assertEqual(self.enlace.resolve().stem, "anterior")

    def test_sitio_ajeno(self):
        self.enlace.unlink()
        self.enlace.touch()
        with self.assertRaises(ValueError):
            web.gestionar("nueva")
        self.assertFalse(self.ordenes)

    def test_permisos_inseguros(self):
        (web.BASE / "nueva.conf").chmod(0o666)
        with self.assertRaises(ValueError):
            web.gestionar("nueva")
        self.assertFalse(self.ordenes)

    def test_falta_confirmacion(self):
        with patch("sys.argv", ["gestionar_version.py", "activar"]), redirect_stderr(StringIO()):
            with self.assertRaises(SystemExit) as salida:
                web.main()
        self.assertEqual(salida.exception.code, 2)
        self.assertFalse(self.ordenes)
