"""Pruebas sin red de los controles de caché y de privacidad de los registros."""

from email.message import Message
from hashlib import sha256
import unittest
from unittest.mock import Mock, patch

from scripts import comprobar_publicacion as web
from scripts.produccion.auditar_89 import INICIO, accesos


class PublicacionTests(unittest.TestCase):
    def test_control_nuevo_no_oculta_cache_antigua(self):
        huellas = {web.CSS[1:]: sha256(b"nuevo").hexdigest()}
        with patch.object(web, "obtener", side_effect=[(b"viejo", "HIT"), (b"nuevo", "MISS")]):
            self.assertFalse(web.comprobar_css(None, huellas))
        with patch.object(web, "obtener", return_value=(b"nuevo", "HIT")):
            self.assertTrue(web.comprobar_css(None, huellas))

    def test_rechazar_redireccion_error_y_html_en_lugar_de_figura(self):
        for codigo in (301, 500, 200):
            with self.subTest(codigo=codigo):
                conexion = Mock()
                respuesta = conexion.getresponse.return_value
                respuesta.status = codigo
                respuesta.headers = Message()
                respuesta.headers["Content-Type"] = "text/html" if codigo == 200 else "image/png"
                respuesta.read.return_value = b"contenido"
                with self.assertRaises(RuntimeError):
                    web.obtener(conexion, "/figura", "image/.+")

    def test_resumen_sin_datos_de_la_peticion(self):
        linea = ('192.0.2.1 - - [09/Dec/2026:19:15:00 +0000] '
                 '"POST /privado/fisicarm/capitulo/123/change/?clave=abc HTTP/1.1" 500 199')
        informe = accesos([linea] * 11, INICIO, "/privado/")
        self.assertEqual(informe["500"], 11)
        self.assertEqual(informe["detalle_5xx"], [
            ["09/Dec/2026:19:15:00 +0000", "500", "POST", "panel/capitulo/change"]
        ] * 10)
        for valor in ("192.0.2.1", "privado", "123", "clave", "abc"):
            self.assertNotIn(valor, str(informe))


if __name__ == "__main__":
    unittest.main()
