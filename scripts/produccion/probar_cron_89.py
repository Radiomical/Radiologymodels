"""Pruebas con un crontab simulado. No se toca el cron del sistema."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import cron_89 as c


class Cron(unittest.TestCase):
    def setUp(self):
        temporal = TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.home = Path(temporal.name)
        self.orden = ("0 2 * * * " + str(self.home) + "/webpage/appprojectenv/bin/python ").encode()
        self.otras = b"# comentario\nPATH=/bin\n30 4 * * * /bin/true\n"
        self.original = self.otras + b"".join(self.orden + os.fsencode(self.home / p) + b"\n" for p in c.PROGRAMAS)

    def test_segundo_intento_y_retorno(self):
        estado = [self.original]
        def instalar(*args, **kw):
            estado.append(kw["input"])
        mascara = os.umask(0o077)
        self.addCleanup(os.umask, mascara)
        with patch.object(c, "leer", lambda: estado[-1]), patch.object(c.sp, "run", instalar):
            c.cambiar(self.home, False)
            c.cambiar(self.home, False)
            self.assertEqual(len(estado), 2)
            self.assertTrue(estado[-1].startswith(self.otras))
            self.assertEqual(estado[-1].count(c.MARCA), 2)
            c.cambiar(self.home, True)
            self.assertEqual(estado[-1], self.original)
            estado.append(self.original + b"# cambio\n")
            with self.assertRaises(RuntimeError):
                c.cambiar(self.home, False)

    def test_rechazar_diferencias(self):
        for datos in (self.otras, self.original * 2, self.original.replace(b"0 2 ", b"0 3 "),
                      self.original.replace(b".py", b".py && otro")):
            with self.assertRaises(RuntimeError):
                c.comentar(datos, self.home)
        p = self.home / c.PROGRAMAS[0]
        p.parent.mkdir()
        p.touch()
        with self.assertRaises(RuntimeError):
            c.comentar(self.original, self.home)
