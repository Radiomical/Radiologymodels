"""8.10. Ejecutar por stdin con sudo python3 -I -B. No recibe rutas del operador."""
import argparse
import ctypes
import fcntl
import hashlib
import os
from pathlib import Path
import pwd
import signal
import stat
import subprocess as sp
import tempfile
import time
from urllib.parse import quote

BASE = Path("/etc/radiologymodels")
HOME = Path("/home/adminuser")
VIEJO = HOME / "webpage/Media"
NUEVO = HOME / "Media"
UNIDAD = Path("/etc/systemd/system/gunicorn-rm.service.d/operacion.conf")
PERFIL = Path("/opt/radiologymodels/operacion_rm.py")
AJUSTE = b'\n# Almacen independiente del codigo y del retorno historico.\nMEDIA_ROOT = RAIZ_CANDIDATA.parent / "Media"\n'
DOMINIO = "radiologymodels.com"


def exigir(valor, mensaje):
    if not valor:
        raise RuntimeError(mensaje)


def ejecutar(*args, datos=None):
    r = sp.run(args, input=datos or b"", capture_output=True, timeout=100)
    exigir(not r.returncode, "Fallo en " + str(args[0]) + " " + str(args[1]) + " (codigo %d)" % r.returncode)
    return r.stdout


def propiedad(unidad, campo):
    return ejecutar("systemctl", "show", unidad, "-p", campo, "--value").decode().strip()


def intercambio(a, b, volver):
    """RENAME_EXCHANGE conserva el directorio, sus inodos y un alias para la web anterior."""
    renombrar = ctypes.CDLL(None, use_errno=True).renameat2
    if volver:
        exigir(a.is_symlink() and os.readlink(a) == str(b) and b.resolve(strict=True) == b, "Alias distinto.")
    else:
        exigir(a.resolve(strict=True) == a and a.is_dir() and not os.path.lexists(b), "Destino ocupado.")
        b.symlink_to(b)
    if renombrar(-100, os.fsencode(a), -100, os.fsencode(b), 2):
        if not volver and b.is_symlink() and os.readlink(b) == str(b):
            b.unlink()
        raise OSError(ctypes.get_errno(), "No se pudo intercambiar Media")
    if volver:
        # Tras la inversión solo se retira el enlace que apunta a sí mismo.
        exigir(b.is_symlink() and os.readlink(b) == str(b), "Revisar el enlace temporal.")
        b.unlink()


def mover(volver):
    # La modificación del HOME se realiza sin privilegios, incluso en el retorno.
    pid = os.fork()
    if not pid:
        try:
            u = pwd.getpwnam("adminuser")
            os.setgroups([])
            os.setgid(u.pw_gid)
            os.setuid(u.pw_uid)
            intercambio(VIEJO, NUEVO, volver)
        except BaseException:
            os._exit(1)
        os._exit(0)
    exigir(os.waitpid(pid, 0)[1] == 0, "Intercambio de Media no confirmado.")


def cambios(volver):
    """Ambos perfiles de Nginx deben apuntar al directorio real por disable_symlinks."""
    origen, destino = (NUEVO, VIEJO) if volver else (VIEJO, NUEVO)
    resultado = {}
    for p in (BASE / "nueva.conf", BASE / "anterior.conf", UNIDAD, PERFIL):
        info = p.lstat()
        exigir(p.resolve() == p and stat.S_ISREG(info.st_mode) and info.st_uid == info.st_gid == 0
               and stat.S_IMODE(info.st_mode) == 0o644, "Control inesperado " + p.name)
        antes = p.read_bytes()
        if p == PERFIL:
            exigir(b"from Webb.settings_archivos import *" in antes and
                   (antes.endswith(AJUSTE) if volver else b"MEDIA_ROOT" not in antes), "Perfil distinto.")
            despues = antes[:-len(AJUSTE)] if volver else antes + AJUSTE
            compile(despues, str(p), "exec")
        else:
            patron = "ReadWritePaths={}\n" if p == UNIDAD else "alias {}/;"
            # Los controles originales pueden haberse generado con CRLF en Windows.
            if p == UNIDAD and b"\r\n" in antes:
                patron = "ReadWritePaths={}\r\n"
            clave = patron.format(origen).encode()
            exigir(antes.count(clave) == 1, "Ruta inesperada en " + p.name)
            despues = antes.replace(clave, patron.format(destino).encode())
        resultado[p] = (antes, despues)
    return resultado


def reemplazar(p, anterior, nuevo):
    exigir(p.read_bytes() == anterior, "Cambio concurrente en " + p.name)
    with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as f:
        f.write(nuevo)
        f.flush()
        os.fchmod(f.fileno(), 0o644)
        os.fsync(f.fileno())
    os.replace(f.name, p)


def inventario(raiz):
    """El lector de Nginx comprueba cada fichero sin enviar nombres al operador."""
    programa = """
from pathlib import Path
import os, sys, hashlib, json
base = Path(sys.argv[1])
filas = []
ejemplo = None
for p in sorted(base.rglob('*')):
    if p.is_symlink() or os.access(p, os.W_OK):
        sys.exit(2)
    if p.is_dir():
        continue
    if not p.is_file():
        sys.exit(3)
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    nombre = p.relative_to(base).as_posix()
    filas.append((nombre, h))
    if not ejemplo and p.suffix.lower() in ('.jpg','.png','.jpeg') and nombre.isascii():
        ejemplo = (nombre,h)
print(json.dumps([len(filas),hashlib.sha256(repr(filas).encode()).hexdigest(),ejemplo]))
"""
    import json
    datos = json.loads(ejecutar("sudo", "-n", "-u", "www-data", "--", "/usr/bin/python3",
                                "-I", "-B", "-", str(raiz), datos=programa.encode()))
    exigir(datos[0] == 1361 and datos[2], "Revisar el inventario de medios.")
    return datos


def web(ejemplo):
    for ruta in ("/", "/fisica-rm/", "/fisica-rm/laboratorio/", "/img/" + quote(ejemplo[0])):
        for intento in range(12):
            r = sp.run(["curl", "-q", "--noproxy", "*", "-s", "--max-time", "6",
                        "--resolve", DOMINIO + ":443:127.0.0.1", "-i", "-w", "%{http_code}",
                        "https://" + DOMINIO + ruta], capture_output=True)
            cab, _, cuerpo = r.stdout.partition(b"\r\n\r\n")
            if (not r.returncode and cuerpo[-3:] == b"200" and b"x-rm-version: nueva" in cab.lower()
                    and (not ruta.startswith("/img/") or hashlib.sha256(cuerpo[:-3]).hexdigest() == ejemplo[1])):
                break
            time.sleep(1)
        else:
            raise RuntimeError("Revisar HTTPS de " + ("/img/" if ruta.startswith("/img/") else ruta))


def recargar():
    ejecutar("/usr/sbin/nginx", "-t")
    ejecutar("systemctl", "daemon-reload")
    ejecutar("systemctl", "reload", "nginx")
    ejecutar("systemctl", "restart", "gunicorn-rm.service")


def comprobar(raiz, previo):
    web(previo[2])
    exigir(str(raiz) in propiedad("gunicorn-rm", "ReadWritePaths").split(), "Permisos de systemd distintos.")
    exigir(inventario(raiz) == previo, "Ha cambiado el contenido de Media.")
    # Verificar Django con la identidad del servicio. No se conecta a PostgreSQL.
    codigo = HOME / "webpage_nueva/codigo-6f09ee4"
    programa = """import sys, os
from pathlib import Path
sys.path[:0] = ['/opt/radiologymodels', sys.argv[1]]
import operacion_rm as o
p = Path(sys.argv[2])
if o.MEDIA_ROOT != p or not os.access(p, os.W_OK):
    sys.exit(1)
"""
    ejecutar("sudo", "-n", "-u", "adminuser", "-g", "www-data", "--", "/usr/bin/env", "-i",
             "HOME=" + str(HOME), "PATH=/usr/bin:/bin", HOME / "webpage_nueva/entorno/bin/python",
             "-I", "-B", "-", codigo, raiz, datos=programa.encode())


def trasladar(volver=False):
    origen, destino = (NUEVO, VIEJO) if volver else (VIEJO, NUEVO)
    configuraciones = cambios(volver)
    previo = inventario(origen)
    web(previo[2])
    print("Inventario de 1361 medios y HTTPS inicial verificados.", flush=True)
    aplicados = []
    movido = False
    try:
        for p, (antes, despues) in configuraciones.items():
            reemplazar(p, antes, despues)
            aplicados.append(p)
        ejecutar("/usr/sbin/nginx", "-t")
        mover(volver)
        movido = True
        recargar()
        comprobar(destino, previo)
    except BaseException:
        print("Recuperando las rutas previas.", flush=True)
        for p in reversed(aplicados):
            reemplazar(p, *reversed(configuraciones[p]))
        if movido:
            mover(not volver)
            recargar()
        comprobar(origen, previo)
        print("Retorno de Media verificado.", flush=True)
        raise
    print("Media verificada en", destino, "con las mismas 1361 huellas, Django, systemd y HTTPS.", flush=True)


def reactivar():
    ejecutar("systemctl", "enable", "--now", "gunicorn.socket")
    ejecutar("systemctl", "start", "gunicorn.service")
    ejecutar("systemctl", "is-active", "--quiet", "gunicorn.service")
    print("Servicio anterior y socket recuperados. El tráfico sigue en la nueva web.", flush=True)


def retirar():
    exigir(VIEJO.is_symlink() and VIEJO.resolve() == NUEVO, "Primero independizar Media.")
    cambios(True)
    previo = inventario(NUEVO)
    comprobar(NUEVO, previo)
    exigir(propiedad("gunicorn.socket", "UnitFileState") == "enabled"
           and propiedad("gunicorn.service", "UnitFileState") == "disabled", "Revisar estado anterior.")
    try:
        ejecutar("systemctl", "disable", "gunicorn.socket")
        ejecutar("systemctl", "stop", "gunicorn.socket", "gunicorn.service")
        for unidad in ("gunicorn.socket", "gunicorn.service"):
            exigir(propiedad(unidad, "ActiveState") == "inactive" and
                   propiedad(unidad, "UnitFileState") == "disabled", "Retirada incompleta.")
        web(previo[2])
    except BaseException:
        reactivar()
        raise
    print("Gunicorn anterior y socket inactivos y deshabilitados. HTTPS nuevo verificado.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("accion", choices=("trasladar", "revertir", "retirar", "reactivar", "completar"))
    accion = parser.parse_args().accion
    exigir(os.geteuid() == 0 and os.environ.get("SUDO_USER") == "adminuser", "Operador inesperado.")
    descriptor = os.open(BASE, os.O_DIRECTORY | os.O_NOFOLLOW)
    fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
    sitios = list(Path("/etc/nginx/sites-enabled").glob("*"))
    exigir(len(sitios) == 1 and sitios[0].is_symlink() and sitios[0].lstat().st_uid == 0
           and sitios[0].resolve(strict=True) == BASE / "nueva.conf", "El sitio activo ha cambiado.")
    exigir(propiedad("gunicorn-rm", "UnitFileState") == "enabled" and
           propiedad("gunicorn-rm", "ActiveState") == "active", "Revisar servicio nuevo.")
    # Terminar la verificación o el retorno aunque se cierre la terminal durante la intervención.
    signal.signal(signal.SIGHUP, signal.SIG_IGN)
    signal.signal(signal.SIGPIPE, signal.SIG_IGN)
    if accion == "reactivar":
        reactivar()
    if accion in ("trasladar", "revertir", "completar"):
        trasladar(accion == "revertir")
    if accion in ("retirar", "completar"):
        retirar()


if __name__ == "__main__":
    main()
