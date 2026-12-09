"""Ensayo desechable de 8.8.1 con Gunicorn real y systemd simulado."""
import os
from pathlib import Path
import shlex
import stat
import subprocess as sp
import sys
from types import SimpleNamespace
from unittest.mock import patch

import instalar_881 as vm
from inventario_881 import inventario
import probar_permisos as base
from previa import exigir, servicio


def probar():
    # Esta prueba comprueba primero los montajes tmpfs y el aislamiento de red.
    base.probar()
    esperado = inventario()
    origen = base.RAIZ / "publico/static"
    sitio = Path("/var/www/prueba")
    temporal = Path("/var/www/privado")
    temporal.mkdir()
    lote = temporal / "sitio"
    # Una discrepancia o un enlace deben detener la copia antes de publicar.
    nombre = next(iter(esperado))
    enlace = temporal / "enlace"
    enlace.symlink_to(origen / nombre)
    try:
        vm.leer(enlace, base.USUARIO)
    except OSError as error:
        import errno
        exigir(error.errno == errno.ELOOP, "Error inesperado al rechazar el enlace.")
    else:
        raise RuntimeError("Se siguió un enlace.")
    try:
        vm.cotejar(origen, {nombre: "0" * 64}, base.USUARIO)
    except RuntimeError as error:
        exigir("Cambió un archivo" in str(error), "Fallo imprevisto al comparar.")
    else:
        raise RuntimeError("Se admitió una huella falsa.")
    print("Enlace y SHA-256 incorrecto rechazados.")
    vm.cotejar(origen, esperado, base.USUARIO, lote / "static")
    os.chown(lote, 0, base.WWW)
    lote.chmod(0o750)
    propietario = SimpleNamespace(pw_uid=base.USUARIO, pw_gid=base.USUARIO)
    os.chown(base.MEDIA, base.USUARIO, base.USUARIO)
    base.MEDIA.chmod(0o775)
    ruta = temporal / vm.SERVICIO
    ruta.write_bytes(Path("/lote/control/gunicorn-rm.service").read_bytes())
    destino = Path("/tmp") / vm.SERVICIO
    with vm.directorio(base.MEDIA) as fd, patch.object(vm, "UNIDAD", destino), patch.object(vm, "PUBLICO", sitio):
        with patch.object(vm, "ejecutar", return_value="inactive"), patch.object(vm.sp, "run"), \
                patch.object(vm, "comprobar", side_effect=RuntimeError("fallo simulado")):
            try:
                vm.publicar(lote, ruta, fd, propietario, base.CODIGO, base.MEDIA, [])
            except RuntimeError as error:
                exigir(str(error) == "fallo simulado", "Fallo imprevisto.")
            else:
                raise RuntimeError("No se detectó el fallo.")
        exigir(not sitio.exists() and not destino.exists() and lote.exists()
               and base.MEDIA.stat().st_gid == base.USUARIO and stat.S_IMODE(os.fstat(fd).st_mode) == 0o775,
               "Falló la recuperación de permisos o archivos.")
        print("Retorno de grupo, modo, estáticos y unidad verificado.")
        with vm.herencia(fd, propietario):
            lote.rename(sitio)
            env = dict(PATH="/usr/bin:/bin", PYTHONPATH=str(base.CODIGO), HOME=str(base.HOME),
                       PYTHONDONTWRITEBYTECODE="1", DJANGO_SETTINGS_MODULE="Webb.settings_produccion")
            orden = shlex.split(ruta.read_text().split("ExecStart=")[1].splitlines()[0])
            orden[0] = "/opt/candidata/entorno/bin/gunicorn"
            with servicio(base.como(base.USUARIO) + orden, base.SOCKET, env, base.CODIGO):
                recuento = sp.check_output(base.como(base.WWW) + [sys.executable, "-I", "-B", "-c",
                    vm.SONDA, str(base.MEDIA), str(base.CODIGO), str(sitio / "static"), str(base.SOCKET)])
                exigir(recuento.strip() == b"1 1442", "Sonda privada incorrecta.")
    exigir(stat.S_IMODE(base.MEDIA.stat().st_mode) == 0o2750, "Falta la herencia.")
    print("Copia y sonda privada 301 verificadas con www-data.")


if __name__ == "__main__":
    probar()
