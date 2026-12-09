"""Instalar únicamente la candidata 8.8.1. Compatible con Python 3.8 de Ubuntu."""
from contextlib import contextmanager
import fcntl
import grp
import hashlib
import os
from pathlib import Path
import pwd
import stat
import subprocess as sp
from tempfile import TemporaryDirectory
import time

SERVICIO = "gunicorn-rm.service"
UNIDAD = Path("/etc/systemd/system") / SERVICIO
PUBLICO = Path("/var/www/radiologymodels-rm")
SOCKET = Path("/run/gunicorn-rm/web.sock")
WWW = grp.getgrnam("www-data").gr_gid


def exigir(ok, motivo):
    if not ok:
        raise RuntimeError(motivo)


def ejecutar(*args, **opciones):
    return sp.run(args, check=True, capture_output=True, timeout=60, **opciones).stdout.decode().strip()


@contextmanager
def directorio(ruta):
    """Abrir por componentes sin seguir enlaces, incluso bajo el directorio del usuario."""
    fd = os.open("/", os.O_DIRECTORY)
    try:
        for nombre in ruta.parts[1:]:
            hijo = os.open(nombre, os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = hijo
        yield fd
    finally:
        os.close(fd)


def leer(ruta, uid):
    with directorio(ruta.parent) as carpeta:
        fd = os.open(ruta.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=carpeta)
        with os.fdopen(fd, "rb") as archivo:
            info = os.fstat(fd)
            exigir(stat.S_ISREG(info.st_mode) and info.st_uid == uid and info.st_nlink == 1,
                   "Propietario o tipo de archivo inesperado.")
            return archivo.read()


def cotejar(base, huellas, uid, copia=None):
    """Solo copiar archivos presentes en el inventario generado independientemente en Docker."""
    for nombre, sha in huellas.items():
        exigir(not Path(nombre).is_absolute() and ".." not in Path(nombre).parts, "Ruta inválida.")
        datos = leer(base / nombre, uid)
        exigir(hashlib.sha256(datos).hexdigest() == sha, "Cambió un archivo de " + base.name)
        if copia:
            destino = copia / nombre
            destino.parent.mkdir(parents=True, exist_ok=True)
            with destino.open("xb") as salida:
                salida.write(datos)
                os.fchown(salida.fileno(), 0, WWW)
                os.fchmod(salida.fileno(), 0o640)
    if copia:
        for ruta in [copia] + [p for p in copia.rglob("*") if p.is_dir()]:
            os.chown(ruta, 0, WWW)
            ruta.chmod(0o750)
        cotejar(copia, huellas, 0)


@contextmanager
def herencia(fd, cuenta):
    """Cambiar solo la raíz compartida. Restituir su grupo y modo si falla la comprobación."""
    info = os.fstat(fd)
    modo = stat.S_IMODE(info.st_mode)
    exigir((info.st_uid, info.st_gid, modo) == (cuenta.pw_uid, cuenta.pw_gid, 0o775)
           and not any("acl" in x for x in os.listxattr(fd)), "Media cambió desde el inventario.")
    try:
        os.fchown(fd, -1, WWW)
        os.fchmod(fd, 0o2750)
        yield
    except BaseException:
        os.fchown(fd, -1, info.st_gid)
        os.fchmod(fd, modo)
        raise


# Esta sonda se ejecuta sin privilegios. El HTTP sin X-Forwarded-Proto debe
# redirigir antes de consultar vistas o modelos de la base de producción.
SONDA = """
import http.client, os, socket, sys
from pathlib import Path
media, codigo, static, canal = map(Path, sys.argv[1:])
def exigir(ok):
    if not ok:
        raise RuntimeError("Permisos inesperados")
def error(e):
    raise e
def contar(base):
    total = 0
    for raiz, dirs, archivos in os.walk(base, onerror=error):
        exigir(not os.access(raiz, os.W_OK))
        for n in dirs + archivos:
            p = Path(raiz) / n
            exigir(not p.is_symlink() and os.access(p, os.R_OK) and not os.access(p, os.W_OK))
        total += len(archivos)
    return total
exigir(not os.access(codigo, os.R_OK) and not os.access(codigo.parent / 'privado/conexion.json', os.R_OK))
exigir(os.access(canal, os.W_OK) and not os.access(canal.parent, os.W_OK))
with socket.socket(socket.AF_UNIX) as s:
    s.settimeout(6)
    s.connect(str(canal))
    s.sendall(b'HEAD / HTTP/1.1\\r\\nHost: radiologymodels.com\\r\\nConnection: close\\r\\n\\r\\n')
    r = http.client.HTTPResponse(s)
    r.begin()
    exigir(r.status == 301 and r.getheader('Location') == 'https://radiologymodels.com/')
print(contar(media), contar(static))
"""


def original():
    pids = []
    for unidad in ("nginx", "gunicorn"):
        ejecutar("systemctl", "is-active", "--quiet", unidad)
        pids.append(int(ejecutar("systemctl", "show", unidad, "-p", "MainPID", "--value")))
    for recurso in ("/", "/static/radiologymodels-v1.js", "/static/assets/css/radiologymodels-v1.css"):
        estado = ejecutar("curl", "-q", "--noproxy", "*", "--silent", "--max-time", "8",
                          "--resolve", "radiologymodels.com:443:127.0.0.1", "-o", "/dev/null",
                          "-w", "%{http_code}", "https://radiologymodels.com" + recurso)
        exigir(estado == "200", "Revisar el HTTPS original.")
    return pids


def comprobar(cuenta, codigo, media, inicial):
    propiedades = dict(linea.split("=", 1) for linea in ejecutar(
        "systemctl", "show", SERVICIO, "--all", "-p", "FragmentPath,DropInPaths,User,Group,WorkingDirectory,"
        "ProtectSystem,ProtectHome,NoNewPrivileges,UnitFileState,ReadWritePaths").splitlines())
    esperado = dict(FragmentPath=str(UNIDAD), DropInPaths="", User=cuenta.pw_name, Group="www-data",
                    WorkingDirectory=str(codigo), ProtectSystem="strict", ProtectHome="read-only",
                    NoNewPrivileges="yes", UnitFileState="static", ReadWritePaths=str(SOCKET.parent))
    errores = [k for k in esperado if propiedades.get(k) != esperado[k]]
    exigir(not errores, "Revisar opciones efectivas " + str({k: propiedades.get(k) for k in errores}))
    ejecutar("systemctl", "start", SERVICIO)
    for intento in range(30):
        if SOCKET.exists():
            break
        time.sleep(0.5)
    info = SOCKET.lstat()
    exigir(stat.S_ISSOCK(info.st_mode) and info.st_gid == WWW and info.st_uid == cuenta.pw_uid
           and stat.S_IMODE(info.st_mode) == 0o770, "Revisar socket.")
    recuento = ejecutar("sudo", "-n", "-u", "www-data", "--", "/usr/bin/python3", "-I", "-B", "-c",
                        SONDA, str(media), str(codigo), str(PUBLICO / "static"), str(SOCKET))
    exigir(recuento == "1361 1442", "Revisar recuentos públicos " + recuento)
    ejecutar("systemctl", "is-active", "--quiet", SERVICIO)
    exigir(original() == inicial, "Cambió un servicio original.")
    print("Socket privado 301. www-data lee 1361 medios y 1442 estáticos sin escritura ni acceso privado.")
    print("Gunicorn nuevo activo sin habilitar al arranque. Nginx y Gunicorn originales sin cambios. HTTPS 200.")


def instalar(usuario, unidad, archivos, estaticos):
    exigir(os.geteuid() == 0 and os.environ.get("SUDO_USER") == usuario, "Revisar usuario SSH.")
    cuenta = pwd.getpwnam(usuario)
    home = Path(cuenta.pw_dir)
    exigir(cuenta.pw_uid > 0 and home == Path("/home") / usuario, "Cuenta inesperada.")
    raiz = home / "webpage_nueva"
    codigo = raiz / "codigo-6f09ee4"
    media = home / "webpage/Media"
    os.umask(0o077)
    for p in (PUBLICO.parent, UNIDAD.parent):
        exigir(p.resolve() == p and p.stat().st_uid == 0 and not p.stat().st_mode & 0o022, "Destino inseguro.")
    with directorio(PUBLICO.parent) as padre, directorio(media) as fd:
        fcntl.flock(padre, fcntl.LOCK_EX | fcntl.LOCK_NB)
        exigir(not any(os.path.lexists(p) for p in (PUBLICO, UNIDAD, str(UNIDAD) + ".d", SOCKET.parent)),
               "Destino ocupado. No se sustituirá la instalación.")
        carga = sp.run(["systemctl", "show", SERVICIO, "-p", "LoadState", "--value"],
                       capture_output=True, timeout=15)
        exigir(carga.stdout.strip() == b"not-found" and carga.returncode in (0, 4),
               "Ya existe otra unidad o no se pudo comprobar.")
        inicial = original()
        exigir(len(archivos) == 1582 and len(estaticos) == 1442, "Inventario incompleto.")
        cotejar(codigo, archivos, cuenta.pw_uid)
        exigir(leer(raiz / "preparacion/6f09ee4" / SERVICIO, cuenta.pw_uid) == unidad, "Unidad diferente.")
        with TemporaryDirectory(dir=PUBLICO.parent, prefix=".rm-") as tmp:
            lote = Path(tmp) / "sitio"
            cotejar(raiz / "publico/static", estaticos, cuenta.pw_uid, lote / "static")
            os.chown(lote, 0, WWW)
            lote.chmod(0o750)
            # Evitar que systemd tenga que leer como root un fichero de entorno del usuario.
            servicio = Path(tmp) / SERVICIO
            servicio.write_bytes(unidad.replace(b"EnvironmentFile=" + os.fsencode(raiz / "entorno-tls.conf"),
                                  b"Environment=SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt"))
            ejecutar("systemd-analyze", "--man=no", "verify", str(servicio))
            print("Código, estáticos y unidad verificados.", flush=True)
            publicar(lote, servicio, fd, cuenta, codigo, media, inicial)


def publicar(lote, servicio, fd, cuenta, codigo, media, inicial):
    """Retirar solo elementos creados por esta ejecución si falla la prueba privada."""
    creado = instalado = False
    try:
        lote.rename(PUBLICO)
        creado = True
        with UNIDAD.open("xb") as salida:
            instalado = True
            salida.write(servicio.read_bytes())
            os.fchmod(salida.fileno(), 0o644)
        ejecutar("systemctl", "daemon-reload")
        with herencia(fd, cuenta):
            comprobar(cuenta, codigo, media, inicial)
    except BaseException:
        if instalado:
            sp.run(["systemctl", "stop", SERVICIO], timeout=60, capture_output=True)
            exigir(ejecutar("systemctl", "show", SERVICIO, "-p", "ActiveState", "--value")
                   in ("inactive", "failed"), "Revisar manualmente la unidad nueva.")
            exigir(UNIDAD.read_bytes() == servicio.read_bytes(), "La unidad ha cambiado. Revisar.")
            UNIDAD.unlink()
            ejecutar("systemctl", "daemon-reload")
        if creado:
            PUBLICO.rename(lote)
        print("Instalación cancelada. Revisar antes de repetir.", flush=True)
        raise


if __name__ == "__main__":
    try:
        instalar(*DATOS)
    except sp.CalledProcessError as error:
        raise SystemExit("Falló la comprobación de " + error.cmd[0] + " (código %d)." % error.returncode)
