"""Diagnóstico de solo lectura con el entorno Django anterior, sin imprimir líneas de cron."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import time


def tareas():
    contenido = sp.check_output(["crontab", "-l"], text=True)
    horarios = []
    for linea in contenido.splitlines():
        if linea.lstrip().startswith("#") or not re.search("webpage|appprojectenv", linea):
            continue
        partes = linea.split(maxsplit=5)
        normal = len(partes) == 6 and all(re.fullmatch(r"[0-9*/,-]+", p) for p in partes[:5])
        horarios.append([" ".join(partes[:5]) if normal else "especial",
                         bool(re.search("drive", linea, re.I))])
    return horarios, bool(re.search(r"(?m)^\s*(CRON_TZ|TZ)\s*=", contenido))


def informe():
    from dotenv import load_dotenv
    load_dotenv("secrets/.env")
    os.environ["DJANGO_SETTINGS_MODULE"] = "Webb.settings"
    os.environ["PGOPTIONS"] = "-c default_transaction_read_only=on -c statement_timeout=6000"
    import django
    django.setup()
    from django.db import connection
    with connection.cursor() as c:
        c.execute("SHOW transaction_read_only")
        if c.fetchone()[0] != "on":
            raise RuntimeError("Lectura no confirmada")
        c.execute("""SELECT count(*), count(*) FILTER (WHERE xact_start IS NOT NULL),
                     count(*) FILTER (WHERE usename IS DISTINCT FROM current_user)
                     FROM pg_stat_activity WHERE datname=current_database() AND pid<>pg_backend_pid()
                     AND backend_type='client backend'""")
        sesiones = c.fetchone()
        c.execute("""SELECT count(*), count(*) FILTER (WHERE has_table_privilege(oid,'UPDATE'))
                     FROM pg_class WHERE relnamespace='public'::regnamespace AND relkind='r'""")
        tablas = c.fetchone()
        # Detectar cambios concurrentes incluso si el número de filas termina siendo el mismo.
        c.execute("""SELECT relid, n_tup_ins, n_tup_upd, n_tup_del FROM pg_stat_user_tables
                     WHERE schemaname='public' ORDER BY relid""")
        contadores = c.fetchall()
        c.execute("""SELECT sequencename, last_value FROM pg_sequences
                     WHERE schemaname='public' ORDER BY sequencename""")
        secuencias = c.fetchall()
        c.execute("SELECT stats_reset FROM pg_stat_database WHERE datname=current_database()")
        marca = hashlib.sha256(repr((contadores, secuencias, c.fetchone())).encode()).hexdigest()
    connection.close()
    from django.conf import settings
    from django.urls import reverse
    from django_otp.plugins.otp_totp.models import TOTPDevice
    otp = TOTPDevice.objects.filter(user__is_active=True, user__is_staff=True, confirmed=True).exists()
    correo = [settings.EMAIL_BACKEND.endswith("smtp.EmailBackend"), bool(settings.EMAIL_HOST),
              bool(settings.EMAIL_HOST_USER), bool(settings.EMAIL_HOST_PASSWORD),
              bool(settings.EMAIL_USE_TLS or settings.EMAIL_USE_SSL)]
    panel = hashlib.sha256(reverse("admin:index").encode()).hexdigest()
    connection.close()
    sitio, = Path("/etc/nginx/sites-enabled").glob("*")
    texto = sitio.read_text()
    return dict(marca=marca, otp=otp, correo=correo, panel=panel[:12],
                ruta_estandar=sitio.name == "radiologymodels",
                rutas_libres=[not os.path.lexists(p) for p in ("/etc/radiologymodels", "/opt/radiologymodels",
                    "/etc/systemd/system/gunicorn-rm.service.d", "/run/rm-lectura")], hora=time.strftime("%Y-%m-%d %H:%M %Z %z"), cron=tareas(),
                sesiones_transacciones_otros_roles=sesiones, tablas_con_update=tablas,
                enlace=sitio.is_symlink(), disponible=sitio.resolve().parent == Path("/etc/nginx/sites-available"),
                proxy=texto.count("proxy_pass http://unix:/run/gunicorn.sock;"),
                cabeceras=texto.count("include proxy_params;"), lectura=True,
                servicios=[sp.run(["systemctl", "is-active", "--quiet", s]).returncode == 0
                           for s in ("nginx", "gunicorn", "gunicorn-rm", "cron")])


if __name__ == "__main__":
    try:
        print(json.dumps(informe()))
    except Exception as error:
        sys.exit("Auditoría incompleta " + type(error).__name__)
