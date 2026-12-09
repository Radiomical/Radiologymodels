"""Ensayo con configuraciones inventadas. No necesita SSH, Azure ni permisos de administrador."""
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile


def cargar(nombre):
    ruta = Path(__file__).with_name(nombre + ".py")
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


local = cargar("copiar_configuracion")
remoto = cargar("inventario_configuracion")


def comando(*argumentos):
    if argumentos[0] == "crontab":
        return b"0 1 * * * python ~/webpage/drive.py\n# ~/webpage/pg_dump"
    if argumentos[0] == "curl":
        return b"200"
    if argumentos[0] == "pg_dump":
        return b"pg_dump (PostgreSQL) 12.22"
    return b"active"


class Configuracion(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.raiz = Path(temp.name).resolve()
        self.base = self.raiz / "webpage"
        self.nginx = self.raiz / "nginx"
        for nombre in ("webpage/secrets/.env", "webpage/Webb/secrets/.env",
                       "nginx/nginx.conf", "nginx/sites-enabled/web"):
            ruta = self.raiz / nombre
            ruta.parent.mkdir(parents=True, exist_ok=True)
            ruta.write_bytes(b"VALOR_SINTETICO_PRIVADO")
        for nombre in ("Media", "static", "appprojectenv"):
            (self.base / nombre).mkdir()
        parche = patch.object(remoto, "ejecutar", comando)
        parche.start()
        self.addCleanup(parche.stop)
        self.datos = remoto.recopilar(self.base, self.nginx)
        self.frase = "frase de prueba sintetica"

    def test_lectura_y_verificacion(self):
        carpeta = self.raiz / "copia"
        resumen = local.guardar(self.datos, self.frase, carpeta)
        self.assertFalse(resumen["faltan"] or resumen["omisiones"])
        self.assertEqual(resumen["estado"]["tareas_drive"], 1)
        self.assertEqual(resumen["estado"]["pg_dump"], 12)
        for ruta in carpeta.iterdir():
            self.assertNotIn(b"VALOR_SINTETICO_PRIVADO", ruta.read_bytes())
        leido = local.descifrar((carpeta / "configuracion.rmenc").read_bytes(), self.frase)
        self.assertEqual(leido, self.datos)
        with zipfile.ZipFile(io.BytesIO(leido)) as z:
            self.assertEqual(z.read("proyecto/Webb/secrets/.env"), b"VALOR_SINTETICO_PRIVADO")

    def test_frase_incorrecta_y_manipulacion(self):
        datos = local.cifrar(self.datos, self.frase)
        with self.assertRaises(local.InvalidTag):
            local.descifrar(datos, "otra frase")
        with self.assertRaises(local.InvalidTag):
            local.descifrar(datos[:-1] + bytes([datos[-1] ^ 1]), self.frase)

    def test_falta_secreto(self):
        (self.base / "secrets/.env").unlink()
        resumen = local.verificar(remoto.recopilar(self.base, self.nginx))
        self.assertIn("proyecto/secrets/.env", resumen["faltan"])
        self.assertEqual(resumen["omisiones"], 1)

    def test_entrada_sin_inventariar(self):
        flujo = io.BytesIO(self.datos)
        with zipfile.ZipFile(flujo, "a") as z:
            z.writestr("../fuera", "no permitido")
        with self.assertRaises(ValueError):
            local.verificar(flujo.getvalue())

    def test_sin_sobrescritura_o_escritura_en_git(self):
        with self.assertRaises(FileExistsError):
            local.guardar(self.datos, self.frase, self.raiz)
        with self.assertRaises(ValueError):
            local.guardar(self.datos, self.frase, local.RAIZ / "copia")

    def test_host_invalido(self):
        with self.assertRaises(ValueError):
            local.descargar("-oProxyCommand=ejemplo")


if __name__ == "__main__":
    unittest.main()
