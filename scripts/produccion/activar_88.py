"""Supervisor Linux de 8.8. No ejecuta Django con privilegios de root."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import select
import signal
import stat
import subprocess as sp
import sys
import time
import traceback
from types import ModuleType

BASE = Path("/etc/radiologymodels")
OPT = Path("/opt/radiologymodels")
DROP = Path("/etc/systemd/system/gunicorn-rm.service.d")
DOMINIO = "radiologymodels.com"
PASO = "preparación"
LECTURA = "rm-lectura.service"


def exigir(ok, motivo):
    if not ok:
        raise RuntimeError(motivo)


def paso(texto):
    global PASO
    PASO = texto
    print(texto, flush=True)


def ejecutar(*args, datos=b"", cwd="/", limite=45):
    return sp.run(args, cwd=cwd, input=datos, timeout=limite, capture_output=True, check=True).stdout


def escribir(ruta, datos, modo=0o644):
    """No reutilizar ningún control distinto o modificable por terceros."""
    if not os.path.lexists(ruta):
        with ruta.open("xb") as f:
            f.write(datos)
            os.fchmod(f.fileno(), modo)
    info = ruta.lstat()
    exigir(stat.S_ISREG(info.st_mode) and info.st_uid == 0 and stat.S_IMODE(info.st_mode) == modo
           and ruta.read_bytes() == datos, "Archivo de control diferente.")


def sustituir(ruta, previo, nuevo):
    exigir(ruta.read_bytes() == previo and not ruta.is_symlink(), "Configuración inesperada.")
    aux = ruta.with_suffix(".temporal")
    escribir(aux, nuevo)
    os.replace(aux, ruta)


def web(ruta, codigo=200, metodo="GET", socket=None):
    destino = "https://" + DOMINIO
    opciones = ["--resolve", DOMINIO + ":443:127.0.0.1"]
    if socket:
        destino = "http://" + DOMINIO
        opciones = ["--unix-socket", socket, "-H", "X-Forwarded-Proto: https"]
    for intento in range(10):
        r = sp.run(["curl", "-q", "--noproxy", "*", "--silent", "--max-time", "10",
                    *opciones, "-X", metodo, "-w", "%{http_code}", destino + ruta], capture_output=True)
        if not r.returncode and r.stdout[-3:] == str(codigo).encode():
            return r.stdout[:-3]
        time.sleep(0.6)
    raise RuntimeError("Respuesta HTTP inesperada " + str(r.stdout[-3:]))


def probar(nueva, cerrada, panel, socket=None):
    exigir((b"/fisica-rm/" in web("/", socket=socket)) == nueva, "Portada incorrecta.")
    for p in ("/indice/", "/buscadorrx/", "/contacto/", "/algoritmosdiagnosticos/TIRADS/"):
        web(p, socket=socket)
    if nueva:
        for p in ("/fisica-rm/", "/fisica-rm/laboratorio/"):
            web(p, socket=socket)
    if socket:
        web(panel + "login/", socket=socket)
        return
    for p in ("/static/radiologymodels-v1.js", "/static/assets/css/radiologymodels-v1.css"):
        cuerpo = web(p)
        if nueva:
            exigir(cuerpo == (Path("/var/www/radiologymodels-rm") / p[1:]).read_bytes(), "Estático distinto.")
    for p in ("/MediaPrivada/prueba.png", "/Webb/settings.py", "/.local/transferencias/prueba.zip"):
        web(p, 404)
    web(panel + "login/", 403 if cerrada else 200)
    if cerrada:
        web("/", 405, "POST")


def usuario(interprete, carpeta, args, datos=b"", perfil=None, grupo=False):
    orden = ["sudo", "-n", "-u", USUARIO]
    if grupo:
        orden += ["-g", "www-data"]
    ajustes = ["DJANGO_SETTINGS_MODULE=" + perfil, "PYTHONPATH=" + str(OPT) + ":" + str(carpeta)] if perfil else []
    return ejecutar(*orden, "--", "/usr/bin/env", "-i", "PATH=/usr/bin:/bin", "HOME=" + str(HOME),
                    "SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt", *ajustes,
                    str(interprete), "-B", *args, cwd=carpeta, datos=datos, limite=420)


def auditoria():
    # Igual que la consulta manual verificada: Python lee stdin desde la raíz de la web.
    # Al ejecutar por ruta absoluta, Python 3.8 solo añade el directorio de scripts.
    datos = json.loads(usuario(VIEJO, WEB, ["-"], DATOS["scripts"]["auditar_882.py"]).decode().splitlines()[-1])
    exigir(datos["lectura"] and datos["otp"] and all(datos["correo"]) and all(datos["servicios"])
           and datos["cron"][1] is False and len(datos["cron"][0]) == 2
           and all(h[0] == "0 2 * * *" for h in datos["cron"][0])
           and time.gmtime().tm_hour not in (1, 2)
           and datos["sesiones_transacciones_otros_roles"][1:] == [0, 0],
           "Revisar sesiones, horarios o servicios.")
    return datos["marca"]


# Solo se conservan los campos de correo que ya utiliza la web. Nunca salen de la VM.
PREPARAR = """
from pathlib import Path
import json, os, socket, sys
from dotenv import load_dotenv
load_dotenv("Webb/secrets/.env")
os.environ["DJANGO_SETTINGS_MODULE"]="Webb.settings"
os.environ["PGOPTIONS"]="-c default_transaction_read_only=on"
import django
django.setup()
from django.conf import settings
from django.db import connection
os.umask(0o077)
raiz = Path.home() / "webpage_nueva"
correo = raiz / "privado/correo.json"
campos = "EMAIL_BACKEND EMAIL_HOST EMAIL_PORT EMAIL_HOST_USER EMAIL_HOST_PASSWORD EMAIL_USE_TLS EMAIL_USE_SSL DEFAULT_FROM_EMAIL SERVER_EMAIL".split()
valores = {c:getattr(settings, c) for c in campos}
if correo.is_symlink():
    raise RuntimeError
if not correo.exists():
    with correo.open("x") as f:
        json.dump(valores, f)
if json.loads(correo.read_text()) != valores:
    raise RuntimeError
with connection.cursor() as c:
    c.execute("SELECT current_database(), current_user, inet_server_addr()::text, current_setting('transaction_read_only')")
    bd, rol, ip, lectura = c.fetchone()
if lectura != "on" or not connection.connection.info.ssl_in_use:
    raise RuntimeError
# inet_server_addr() identifica el extremo interno del servidor. El destino de
# libpq se obtiene del socket abierto, duplicando su descriptor sin cerrarlo.
with socket.fromfd(connection.connection.fileno(), socket.AF_INET, socket.SOCK_STREAM) as canal:
    destino, puerto = canal.getpeername()[:2]
host = connection.settings_dict["HOST"].lower().rstrip(".")
def resolver(h):
    return sorted({a[4][0] for a in socket.getaddrinfo(h, 5432, socket.AF_INET, socket.SOCK_STREAM)})
print(json.dumps([bd, rol, destino, puerto, host, resolver(host), resolver(sys.argv[1]), ip == destino]))
"""


def django(archivo, argumentos, entrada, perfil):
    try:
        resultado = usuario(NUEVO, CODIGO, [str(OPT / archivo)] + argumentos, entrada, perfil, True)
    except sp.CalledProcessError as e:
        for linea in e.stdout.decode(errors="replace").splitlines():
            if linea.startswith(("Error controlado", "Error de operación", "28 migraciones confirmadas")):
                print(linea, flush=True)
        raise
    print(resultado.decode().strip(), flush=True)


def preparar():
    global USUARIO, HOME, WEB, VIEJO, NUEVO, CODIGO
    paquete = sys.stdin.buffer.read(DATOS["tamano"])
    USUARIO = os.environ["SUDO_USER"]
    HOME = Path(pwd.getpwnam(USUARIO).pw_dir)
    exigir(os.geteuid() == 0 and USUARIO == DATOS["usuario"] and HOME == Path("/home") / USUARIO,
           "Cuenta inesperada.")
    WEB = HOME / "webpage"
    VIEJO = WEB / "appprojectenv/bin/python"
    raiz = HOME / "webpage_nueva"
    NUEVO = raiz / "entorno/bin/python"
    CODIGO = raiz / "codigo-6f09ee4"
    os.umask(0o077)
    enlace, = Path("/etc/nginx/sites-enabled").glob("*")
    exigir(enlace.is_symlink() and enlace.lstat().st_uid == 0
           and enlace.resolve().parent == Path("/etc/nginx/sites-available")
           and re.fullmatch(r"[a-zA-Z0-9._-]+", enlace.name), "Revisar sitio de partida.")
    exigir(not os.path.lexists(DROP) and not os.path.lexists("/run/rm-lectura"), "Servicio ya preparado.")
    # Los programas ejecutados con privilegios proceden del lanzador local, nunca del HOME remoto.
    for p in (BASE, OPT):
        if not os.path.lexists(p):
            p.mkdir(mode=0o755)
            p.chmod(0o755)
        exigir(p.resolve() == p and p.stat().st_uid == 0 and not p.stat().st_mode & 0o022, "Control inseguro.")
    controles = DATOS["control"]
    for n in ("dominio", "anterior.conf", "nueva.conf"):
        escribir(BASE / n, controles[n])
    escribir(BASE / "enlace.original", os.readlink(enlace).encode(), 0o600)
    escribir(BASE / "sitio.original", enlace.read_bytes(), 0o600)
    for n, fuente in DATOS["scripts"].items():
        escribir(OPT / n, fuente)
    gestor = controles["gestionar_version.py"].replace(b"/etc/nginx/sites-enabled/radiologymodels", os.fsencode(enlace))
    escribir(OPT / "gestionar_version.py", gestor)
    vm = ModuleType("vm")
    exec(compile(DATOS["scripts"]["instalar_881.py"], "instalar_881.py", "exec"), vars(vm))
    vm.cotejar(CODIGO, DATOS["codigo"], pwd.getpwnam(USUARIO).pw_uid)
    vm.cotejar(vm.PUBLICO / "static", DATOS["estaticos"], 0)
    vm.original()
    panel = re.search(rb"location \^~ (/[a-zA-Z0-9_-]+/) ", controles["anterior.conf"]).group(1).decode()
    previo = json.loads(usuario(VIEJO, WEB, ["-c", PREPARAR, DATOS["servidor"]]).splitlines()[-1])
    exigir(previo[2:7] == [DATOS["ip"], 5432, DATOS["alias"], [DATOS["ip"]], [DATOS["ip"]]],
           "El destino TCP o los nombres DNS no coinciden con Azure.")
    print("TCP 5432, TLS y ambos nombres DNS verificados. IP interna igual al destino TCP:", previo[7], flush=True)
    identidad = (json.dumps(previo[:2] + [DATOS["servidor"]]) + "\n").encode()
    exigir(hashlib.sha256(paquete).hexdigest() == DATOS["sha"], "Paquete incompleto.")
    ruta = CODIGO / ".local/transferencias" / ("entrada-" + DATOS["sha"] + ".zip")
    guardar = """import os,sys,hashlib
from pathlib import Path
os.umask(0o077)
p=Path(sys.argv[1])
datos=sys.stdin.buffer.read()
if not p.exists():
    with p.open('xb') as f:
        f.write(datos)
if p.is_symlink() or p.read_bytes()!=datos:
    raise RuntimeError
"""
    usuario(NUEVO, CODIGO, ["-c", guardar, str(ruta)], paquete)
    argumentos = [str(ruta), panel, "--compatibilidad"]
    django("datos_88.py", argumentos, identidad, "Webb.settings_archivos")
    auditoria()
    return enlace, panel, identidad, argumentos


def cambiar(version):
    ejecutar("/usr/bin/python3", "-I", "-B", OPT / "gestionar_version.py", version,
             "--confirmo-compatibilidad", limite=100)


def recargar():
    ejecutar("/usr/sbin/nginx", "-t")
    ejecutar("systemctl", "reload", "nginx")


def apuntar(enlace, destino):
    tmp = enlace.with_name(".rm-" + str(os.getpid()))
    tmp.symlink_to(destino)
    os.replace(tmp, enlace)


def cerrar(enlace, panel):
    # La web antigua se reproduce con las mismas dependencias y acceso de lectura.
    # El socket original se conserva intacto para poder regresar sin esperar otro arranque.
    ejecutar("systemd-run", "--quiet", "--collect", "--unit=" + LECTURA,
             "-p", "User=" + USUARIO, "-p", "Group=www-data", "-p", "WorkingDirectory=" + str(WEB),
             "-p", "RuntimeDirectory=rm-lectura", "-p", "RuntimeDirectoryMode=0750",
             "-p", "ProtectSystem=strict", "-p", "ProtectHome=read-only", "-p", "PrivateTmp=yes",
             "-p", "NoNewPrivileges=yes", "--setenv=PGOPTIONS=-c default_transaction_read_only=on",
             "--setenv=PYTHONDONTWRITEBYTECODE=1", WEB / "appprojectenv/bin/gunicorn",
             "--workers", "1", "--timeout", "60", "--umask", "7",
             "--bind", "unix:/run/rm-lectura/web.sock", "Webb.wsgi:application")
    web("/", socket="/run/rm-lectura/web.sock")
    anterior = DATOS["control"]["anterior.conf"]
    temporal = anterior.replace(b"/run/gunicorn.sock", b"/run/rm-lectura/web.sock")
    exigir(temporal != anterior, "Socket incorrecto.")
    sustituir(BASE / "anterior.conf", anterior, temporal)
    apuntar(enlace, BASE / "anterior.conf")
    recargar()
    cambiar("verificar")
    probar(False, True, panel)
    # Esperar el drenaje de las conexiones abiertas antes de recargar Nginx.
    for _ in range(35):
        if b"worker process is shutting down" not in ejecutar("ps", "-C", "nginx", "-o", "args="):
            break
        time.sleep(1)
    else:
        raise RuntimeError("Quedan peticiones antiguas.")


def normalizar_anterior():
    archivo = BASE / "anterior.conf"
    anterior = DATOS["control"]["anterior.conf"]
    if archivo.read_bytes() != anterior:
        sustituir(archivo, anterior.replace(b"/run/gunicorn.sock", b"/run/rm-lectura/web.sock"), anterior)


def retorno(enlace, iniciado):
    normalizar_anterior()
    # Tras iniciar cambios en la base, preservar la versión anterior con edición cerrada.
    if iniciado:
        apuntar(enlace, BASE / "anterior.conf")
    else:
        apuntar(enlace, (BASE / "enlace.original").read_text())
    recargar()
    if iniciado:
        cambiar("verificar")
    web("/")
    print("Retorno verificado. Edición cerrada:", iniciado, flush=True)


def operar(panel):
    paso("Validación por el socket de la candidata")
    probar(True, False, panel, "/run/gunicorn-rm/web.sock")
    paso("Activación HTTPS en lectura")
    cambiar("activar")
    probar(True, True, panel)
    # Mientras se reinicia exclusivamente el trabajador nuevo, el anterior atiende las consultas.
    cambiar("restaurar")
    paso("Validación del perfil de escritura y subidas")
    django("comprobar_operacion.py", [], b"", "operacion_rm")
    complemento = DATOS["control"]["operacion/archivos.conf"].replace(
        b"Webb.settings_archivos", b"operacion_rm") + b"\nEnvironment=PYTHONPATH=/opt/radiologymodels\n"
    DROP.mkdir(mode=0o755)
    DROP.chmod(0o755)
    escribir(DROP / "operacion.conf", complemento)
    ejecutar("systemctl", "daemon-reload")
    ejecutar("systemctl", "restart", "gunicorn-rm")
    propiedades = ejecutar("systemctl", "show", "gunicorn-rm", "-p", "Environment,ReadWritePaths")
    exigir(b"DJANGO_SETTINGS_MODULE=operacion_rm" in propiedades and all(
        os.fsencode(p) in propiedades for p in (WEB / "Media", CODIGO / "MediaPrivada",
                                                CODIGO / ".local/respaldos-articulos")), "Revisar el complemento.")
    probar(True, False, panel, "/run/gunicorn-rm/web.sock")
    cambiar("activar")
    probar(True, True, panel)
    paso("Apertura de la edición")
    control = DATOS["control"]
    sustituir(BASE / "nueva.conf", control["nueva.conf"], control["operacion/nueva.conf"])
    recargar()
    cambiar("verificar")
    probar(True, False, panel)
    ejecutar("systemctl", "add-wants", "multi-user.target", "gunicorn-rm.service")
    for unidad in ("nginx", "gunicorn", "gunicorn-rm", "cron"):
        ejecutar("systemctl", "is-active", "--quiet", unidad)
    normalizar_anterior()
    print("NUEVA_VERIFICADA", flush=True)


def main():
    def interrumpir(*_):
        raise RuntimeError("Sesión interrumpida.")
    signal.signal(signal.SIGHUP, interrumpir)
    signal.signal(signal.SIGTERM, interrumpir)
    with open("/run/rm-activacion.lock", "a") as bloqueo:
        fcntl.flock(bloqueo, fcntl.LOCK_EX | fcntl.LOCK_NB)
        paso("Comprobación de servicios, permisos y datos en lectura")
        enlace, panel, identidad, argumentos = preparar()
        iniciado = False
        try:
            paso("Cierre temporal de edición")
            cerrar(enlace, panel)
            marca = auditoria()
            print("LECTURA_VERIFICADA", flush=True)
            # EOF, error en la restauración o demora excesiva cancelan antes de escribir.
            exigir(select.select([sys.stdin.buffer], [], [], 900)[0]
                   and sys.stdin.buffer.readline() == b"COPIAS_VERIFICADAS\n", "Copia sin confirmar.")
            paso("Contraste de actividad y plan definitivo")
            exigir(auditoria() == marca, "Cambios en la base durante la copia.")
            probar(False, True, panel)
            iniciado = True
            paso("Migración de PostgreSQL e importación privada")
            django("datos_88.py", argumentos + ["--aplicar"], identidad, "Webb.settings_archivos")
            operar(panel)
        except BaseException:
            retorno(enlace, iniciado)
            raise
        finally:
            if b"/run/rm-lectura/" not in (BASE / "anterior.conf").read_bytes():
                sp.run(["systemctl", "stop", LECTURA], capture_output=True, timeout=40)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("Interrupción", PASO, type(error).__name__, [(Path(f.filename).name, f.lineno)
              for f in traceback.extract_tb(error.__traceback__)[-4:]], flush=True)
        if isinstance(error, sp.CalledProcessError):
            print("Comando", Path(error.cmd[0]).name, "código", error.returncode)
            # Solo el tipo y posiciones del fallo, nunca las líneas de código ni el entorno.
            traza = error.stderr.decode(errors="replace").splitlines()
            if traza:
                if re.fullmatch(r"Auditor.a incompleta [a-zA-Z]+", traza[-1]):
                    print(traza[-1])
                clase = traza[-1].split(":")[0]
                if re.fullmatch(r"[a-zA-Z_.]+", clase):
                    print("Tipo", clase)
                print("Posiciones", re.findall(r"line ([0-9]+), in ", "\n".join(traza))[-5:])
        if type(error) == RuntimeError:
            print(str(error))
        sys.exit(1)
