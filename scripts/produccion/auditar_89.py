"""Observación de la VM. Ningún texto de los registros sale de la máquina."""
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import smtplib
import ssl
import subprocess as sp
import sys

INICIO = datetime(2026, 12, 9, 18, 57, 21, tzinfo=timezone.utc)


def salida(*orden):
    return sp.check_output(orden, timeout=30, stderr=sp.DEVNULL, stdin=sp.DEVNULL).decode(errors="replace")


def clasificar(ruta, panel):
    """Devolver solo categorías o nombres del código, nunca valores de la petición."""
    from urllib.parse import unquote
    ruta = unquote(ruta.split("?", 1)[0])
    if ruta.lower().startswith(panel.lower()):
        resto = ruta[len(panel):].lower().split("/")
        modelo = resto[1] if len(resto) > 1 and resto[0] == "fisicarm" else ""
        accion = next((x for x in ("change", "delete", "add", "login", "history") if x in resto), "otra")
        return "panel/" + (modelo if modelo in ("capitulo", "bloquecontenido", "experimento") else "otro") + "/" + accion
    for prefijo in ("/fisica-rm/figuras/", "/fisica-rm/capitulos/", "/fisica-rm/laboratorio/",
                    "/fisica-rm/", "/static/", "/img/", "/indice/"):
        if ruta.startswith(prefijo):
            return prefijo
    if ruta == "/":
        return "portada"
    # Resolver no ejecuta la vista. No imprimir los argumentos capturados ni la URL.
    from django.urls import Resolver404, resolve
    try:
        vista = resolve(ruta).func
    except Resolver404:
        return "sin vista Django"
    except Exception:
        return "no resuelta"
    return vista.__module__ + "." + getattr(vista, "__name__", "vista")


def accesos(lineas, inicio, panel=None):
    """Solo agrupar por familia HTTP y versión de sección. Ignorar direcciones y parámetros."""
    cuenta = Counter()
    errores = []
    for linea in lineas:
        fecha = re.search(r"\[([^]]+)\]", linea)
        if not fecha:
            cuenta["sin_fecha"] += 1
            continue
        if datetime.strptime(fecha[1], "%d/%b/%Y:%H:%M:%S %z") < inicio:
            continue
        # Nginx también registra solicitudes vacías y clientes que cortan la conexión.
        m = re.match(r' "([^"]*)" (\d{3}) ', linea[fecha.end():])
        if not m:
            cuenta["sin_formato"] += 1
            continue
        cuenta[m[2][0] + "xx"] += 1
        if " /fisica-rm/" in m[1]:
            cuenta["rm"] += 1
        if m[2].startswith(("4", "5")):
            cuenta[m[2]] += 1
        if panel and m[2].startswith("5") and len(errores) < 10:
            partes = m[1].split()
            metodo = partes[0] if partes and partes[0] in ("GET", "POST", "HEAD") else "otro"
            grupo = clasificar(partes[1], panel) if len(partes) >= 2 else "desconocido"
            errores.append([fecha[1], m[2], metodo, grupo])
    return dict(cuenta, detalle_5xx=errores) if errores else dict(cuenta)


def sistema():
    informe = {"utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    for servicio in ("nginx", "gunicorn", "gunicorn-rm", "cron"):
        props = salida("systemctl", "show", servicio, "-p", "ActiveState,NRestarts,MemoryCurrent,UnitFileState")
        d = dict(l.split("=", 1) for l in props.splitlines())
        memoria = d.get("MemoryCurrent", "")
        informe[servicio] = [d["ActiveState"], d["UnitFileState"], int(d["NRestarts"]),
                             int(memoria) // 2**20 if memoria.isdecimal() and int(memoria) < 2**60 else None]
    informe["libre_MiB"] = shutil.disk_usage(Path.home()).free // 2**20
    informe["ram_disponible_MiB"] = int(Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0]) // 1024
    informe["carga_1_5_15"] = [round(x, 2) for x in os.getloadavg()]
    inicio = str(int(INICIO.timestamp()))
    for servicio in ("nginx", "gunicorn-rm", "cron"):
        try:
            log = salida("sudo", "-n", "journalctl", "--no-pager", "-q", "--since=@" + inicio,
                         "-u", servicio, "-o", "cat", "-n", "5000")
            informe[servicio + "_alertas"] = len(re.findall(
                r"(?im)^.*(?:traceback|worker timeout|critical|failed|out of memory|\[error\]).*$", log))
            if servicio == "cron":
                informe["cron_inicio_web"] = sum("CMD (" in l and ("webpage" in l or "appprojectenv" in l)
                                                  for l in log.splitlines())
        except sp.SubprocessError:
            informe[servicio + "_alertas"] = None
    try:
        log = salida("sudo", "-n", "tail", "-n", "20000", "/var/log/nginx/access.log")
        # La ruta real del panel solo se usa dentro de la VM para clasificar la petición.
        try:
            panel = ruta_panel()
        except Exception:
            panel = None
            informe["clasificacion_panel"] = "incompleta"
        informe["accesos"] = accesos(log.splitlines(), INICIO, panel)
        log = salida("sudo", "-n", "tail", "-n", "5000", "/var/log/nginx/error.log")
        informe["nginx_errores"] = sum(l[:19] >= INICIO.strftime("%Y/%m/%d %H:%M:%S")
                                        and re.search(r"\[(error|crit|alert|emerg)\]", l) is not None
                                        for l in log.splitlines())
    except sp.SubprocessError:
        informe["registros_incompletos"] = True
    cron = salida("crontab", "-l")
    try:
        # Contar inicios, sin presentar comandos ni inferir el éxito de la tarea.
        log = salida("sudo", "-n", "journalctl", "--no-pager", "-q", "--since=-24h",
                     "-u", "cron", "-o", "cat", "-n", "5000")
        informe["cron_inicio_web_24h"] = sum("CMD (" in l and ("webpage" in l or "appprojectenv" in l)
                                             for l in log.splitlines())
    except sp.SubprocessError:
        informe["cron_inicio_web_24h"] = None
    informe["tareas_02_UTC"] = sum(bool(re.match(r"^\s*0\s+2\s+\*\s+\*\s+\*\s+", l))
                                   and ("webpage" in l or "appprojectenv" in l) for l in cron.splitlines())
    return informe


def correo(s):
    """Negociar TLS sin autenticar, sin remitentes ni destinatarios."""
    contexto = ssl.create_default_context()
    try:
        if s.EMAIL_USE_SSL:
            with smtplib.SMTP_SSL(s.EMAIL_HOST, s.EMAIL_PORT, timeout=8, context=contexto) as canal:
                return canal.ehlo()[0] == 250
        if s.EMAIL_USE_TLS:
            with smtplib.SMTP(s.EMAIL_HOST, s.EMAIL_PORT, timeout=8) as canal:
                canal.starttls(context=contexto)
                return canal.ehlo()[0] == 250
        return False
    except (OSError, smtplib.SMTPException) as error:
        return type(error).__name__


def ruta_panel():
    """Preparar Django en lectura antes de resolver la URL privada o consultar el contenido."""
    sys.path.insert(0, "/opt/radiologymodels")
    os.environ["DJANGO_SETTINGS_MODULE"] = "operacion_rm"
    os.environ["PGOPTIONS"] = "-c default_transaction_read_only=on -c statement_timeout=8000"
    import django
    django.setup()
    from django.urls import reverse
    return reverse("admin:index")


def sitio():
    ruta_panel()
    from django.conf import settings
    from django.db import connection
    from django.db.migrations.executor import MigrationExecutor
    from django_otp.plugins.otp_totp.models import TOTPDevice
    from FISICARM.models import Capitulo, BloqueContenido, Experimento, BaseTransferencia

    with connection.cursor() as c:
        c.execute("SHOW transaction_read_only")
        if c.fetchone()[0] != "on":
            raise RuntimeError("Lectura no confirmada")
    motor = MigrationExecutor(connection)
    figuras = [b.imagen for b in BloqueContenido.objects.exclude(imagen="").only("imagen") if b.imagen]
    informe = dict(pendientes=len(motor.migration_plan(motor.loader.graph.leaf_nodes())),
                   capitulos=Capitulo.objects.count(), visibles=Capitulo.objects.publicados().count(),
                   bloques=BloqueContenido.objects.count(), figuras=len(figuras),
                   figuras_ausentes=sum(not f.storage.exists(f.name) for f in figuras),
                   fichas=Experimento.objects.count(), publicadas=Experimento.objects.filter(publicado=True).count(),
                   huellas=BaseTransferencia.objects.count(),
                   otp=bool(TOTPDevice.objects.filter(confirmed=True, user__is_staff=True, user__is_active=True).exists()))
    if any(f.name == "last_used_at" for f in TOTPDevice._meta.fields):
        informe["uso_otp_desde_cambio"] = TOTPDevice.objects.filter(
            user__is_staff=True, confirmed=True, last_used_at__gte=INICIO).exists()
    connection.close()
    informe["smtp_tls"] = correo(settings)
    return informe


if __name__ == "__main__":
    for prueba in (sistema, sitio):
        try:
            print(prueba.__name__, json.dumps(prueba()))
        except Exception as error:
            print(prueba.__name__, "incompleta", type(error).__name__)
