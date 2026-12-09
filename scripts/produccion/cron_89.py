"""Desactivar dos entradas obsoletas del usuario web. No ejecuta los programas ni reinicia cron."""
import argparse
import os
from pathlib import Path
import shlex
import shutil
import stat
import subprocess as sp
import sys

MARCA = b"# RM-8.9 desactivada: "
PROGRAMAS = ("gddrive/gdrivecj.py", "webpage/dash_app/views.py")


def exigir(ok, motivo):
    if not ok:
        raise RuntimeError(motivo)


def comentar(datos, home):
    """Preservar byte por byte los comentarios, las variables y las demás tareas."""
    lineas = datos.splitlines(keepends=True)
    destinos = {str(home / p) for p in PROGRAMAS}
    vistos = set()
    for i, original in enumerate(lineas):
        texto = original.decode("utf-8").strip()
        if texto.startswith("#") or not any(p in texto for p in PROGRAMAS):
            continue
        partes = shlex.split(texto)
        exigir(partes[:5] == ["0", "2", "*", "*", "*"], "El horario ha cambiado.")
        exigir(len(partes) >= 7 and partes[5] in {
            str(home / "webpage/appprojectenv/bin" / nombre) for nombre in ("python", "python3")
        } and partes[6] in destinos, "Ha cambiado la orden de cron.")
        exigir(not any(x in texto for x in (";", "|", "&&", "$(", "\x60")), "Revisar orden compuesta.")
        exigir(partes[6] not in vistos and not os.path.lexists(partes[6]), "Destino duplicado o recuperado.")
        vistos.add(partes[6])
        lineas[i] = MARCA + original
    exigir(vistos == destinos, "No aparecen exactamente las dos entradas previstas.")
    return b"".join(lineas)


def leer():
    return sp.check_output(["crontab", "-l"], stderr=sp.PIPE, timeout=15)


def guardar(ruta, datos):
    if not os.path.lexists(ruta):
        with ruta.open("xb") as f:
            f.write(datos)
            f.flush()
            os.fsync(f.fileno())
    info = ruta.lstat()
    exigir(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and info.st_nlink == 1
           and stat.S_IMODE(info.st_mode) == 0o600 and ruta.read_bytes() == datos, "Respaldo diferente o inseguro.")


def cambiar(home, restaurar):
    ubicacion = home / ".rm-cron-89"
    ubicacion.mkdir(mode=0o700, exist_ok=True)
    exigir(ubicacion.resolve() == ubicacion and ubicacion.stat().st_uid == os.getuid()
           and stat.S_IMODE(ubicacion.stat().st_mode) == 0o700, "Directorio inseguro.")
    previo = ubicacion / "original.txt"
    actual = leer()
    if not os.path.lexists(previo):
        exigir(not restaurar, "Falta el respaldo.")
        comentar(actual, home)
        guardar(previo, actual)
    exigir(not previo.is_symlink() and previo.is_file(), "Respaldo inesperado.")
    original = previo.read_bytes()
    guardar(previo, original)
    desactivado = comentar(original, home)
    guardar(ubicacion / "desactivado.txt", desactivado)
    origen, destino = (desactivado, original) if restaurar else (original, desactivado)
    if actual != destino:
        exigir(actual == origen and leer() == origen, "Hay cambios ajenos. Se conserva el crontab actual.")
        sp.run(["crontab", "-"], input=destino, check=True, capture_output=True, timeout=15)
    exigir(leer() == destino, "Revisar el crontab instalado.")
    print("Original restaurado." if restaurar else "Dos tareas desactivadas. Resto del crontab intacto.")
    print("Respaldo privado:", previo)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_mutually_exclusive_group(required=True)
    opciones.add_argument("--desactivar", action="store_true")
    opciones.add_argument("--restaurar", action="store_true")
    args = parser.parse_args()
    try:
        os.umask(0o077)
        home = Path.home()
        exigir(os.getuid() != 0 and home == Path("/home/adminuser"), "Usar el usuario de la web.")
        cambiar(home, args.restaurar)
        print("Cron:", sp.check_output(["systemctl", "is-active", "cron"], text=True).strip())
        print("Recursos para copias:", {p: bool(shutil.which(p)) for p in
                                       ("gpg", "openssl", "rsync", "flock", "tar", "pg_dump")})
        print("Espacio disponible MiB:", shutil.disk_usage(home).free // 2**20)
    except Exception as error:
        sys.exit(str(error) if type(error) == RuntimeError else "Comprobación incompleta " + type(error).__name__)
