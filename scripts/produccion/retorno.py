"""Comprobar el retorno con dos intérpretes y Nginx en el contenedor desechable."""
from contextlib import closing, ExitStack
from http.client import HTTPConnection
from io import BytesIO
import json
import os
from pathlib import Path
import secrets
import signal
import socket
import ssl
import subprocess as sp
import sys
import time
from zipfile import ZipFile

from django.apps import apps
from django.db import connection
from django.urls import reverse
from previa import servicio, exigir, JS, CSS
from sitios import DOMINIO, sitio

TMP = Path("/tmp")
ANTERIOR = TMP / "anterior"
NUEVA = TMP / "web"
PY38 = "/opt/anterior/bin/python3.8"


def entorno(version, servidor=False):
    raiz = ANTERIOR if version == "anterior" else NUEVA
    env = dict(PATH="/usr/bin:/bin", HOME="/tmp", PYTHONDONTWRITEBYTECODE="1",
               CLAVE_PREVIA=secrets.token_urlsafe(48), RECURSOS_PREVIA="/tmp/static",
               VERSION_RM=version, DJANGO_SETTINGS_MODULE="ajustes_retorno",
               SERVIDOR_RM=str(int(servidor)), PYTHONPATH="/pruebas:" + str(raiz))
    if version == "anterior":
        env["LD_LIBRARY_PATH"] = "/opt/anterior/lib"
    return env


def dash():
    """Contrastar las dos PK reales, la relación, los índices únicos y los tipos del ORM."""
    modelos = apps.get_app_config("django_plotly_dash").get_models()
    tipos = {}
    with connection.cursor() as c:
        for modelo in modelos:
            nombre = modelo._meta.model_name
            tabla = modelo._meta.db_table
            c.execute("""SELECT column_name, data_type FROM information_schema.columns
                         WHERE table_schema='public' AND table_name=%s""", [tabla])
            columnas = dict(c.fetchall())
            restricciones = connection.introspection.get_constraints(c, tabla)
            exigir(any(r["primary_key"] and r["columns"] == ["id"] for r in restricciones.values()),
                   "Falta la clave primaria de Dash.")
            for campo in modelo._meta.local_fields:
                if campo.unique:
                    exigir(any(r["unique"] and r["columns"] == [campo.column]
                               for r in restricciones.values()), "Índice único ausente.")
                if campo.many_to_one:
                    ref = campo.target_field
                    exigir(any(r["columns"] == [campo.column] and
                               r["foreign_key"] == (ref.model._meta.db_table, ref.column)
                               for r in restricciones.values()), "Relación Dash incorrecta.")
                    tipos["fk"] = columnas[campo.column]
            tipos[nombre] = columnas["id"]
            tipos[nombre + "_orm"] = modelo._meta.pk.db_type(connection)
        c.execute("""SELECT count(*) FROM information_schema.columns WHERE table_schema='public'
                     AND column_name='editor_origen' AND is_nullable='NO' AND column_default IS NULL""")
        obligatorias = c.fetchone()[0]
    return tipos, obligatorias


def escrituras(informe):
    from AVANCE.models import Escrito_Pensamiento as Entrada
    datos = dict(marca=secrets.token_hex(16), html="<p>Ensayo con <strong>acentos</strong> y ñ.</p>")
    prueba = Entrada.objects.create(title=datos["marca"], Texto=datos["html"], imagen="ensayo.png",
                                     editor_origen="tiptap")
    datos["pk"] = prueba.pk
    if "--compatibilidad" in sys.argv:
        from compatibilidad import altas, escribir_dash
        datos["tablas"] = [m._meta.db_table for m in apps.get_models()
                           if any(f.name == "editor_origen" for f in m._meta.fields)]
        informe["altas_tiptap"] = altas(datos["tablas"], antigua=False)
        informe["escritura_dash_nueva"] = escribir_dash()
    try:
        p = sp.run([PY38, "-B", "/pruebas/lector_anterior.py"], cwd=ANTERIOR, env=entorno("anterior"),
                   input=json.dumps(datos).encode(), stdout=sp.PIPE, check=True, timeout=90)
        informe["anterior"] = json.loads(p.stdout.splitlines()[-1])
        exigir(not informe["anterior"]["fallos"], "Rutas antiguas con errores.")
        prueba.refresh_from_db()
        exigir(prueba.title == datos["marca"] and prueba.Texto == datos["html"] and
               prueba.editor_origen == "tiptap", "La actualización temporal quedó guardada.")
    finally:
        prueba.delete()


def consultar(url, host=DOMINIO, tls=True, metodo="GET"):
    canal = socket.socket(socket.AF_UNIX)
    canal.settimeout(15)
    canal.connect("/tmp/https.sock" if tls else "/tmp/http.sock")
    with closing(HTTPConnection(host)) as cliente:
        if tls:
            contexto = ssl.create_default_context(cafile="/tmp/cert.pem")
            canal = contexto.wrap_socket(canal, server_hostname=host)
        cliente.sock = canal
        # Nginx debe sustituir la cabecera incluso ante una petición manipulada.
        cliente.request(metodo, url, headers={"X-Forwarded-Proto": "http", "Connection": "close"})
        r = cliente.getresponse()
        return r.status, r.headers, r.read()


def comprobar_sitio(version, admin):
    for _ in range(50):
        estado, cabeceras, contenido = consultar("/")
        if estado == 200 and cabeceras.get_all("X-RM-Version") == [version]:
            break
        time.sleep(0.1)
    else:
        raise RuntimeError(f"El proxy no cambió a {version}. HTTP {estado}.")
    nueva = version == "nueva"
    exigir((b"/fisica-rm/" in contenido) == nueva, "Portada incorrecta.")
    for ruta in (JS, CSS, "/img/ensayo.png"):
        archivo = TMP / "Media/ensayo.png" if ruta.startswith("/img/") else (
            TMP if nueva else ANTERIOR) / ruta[1:]
        estado, headers, cuerpo = consultar(ruta)
        exigir(estado == 200 and headers.get_all("X-RM-Version") == [version]
               and cuerpo == archivo.read_bytes(), "Recurso incorrecto.")
    for ruta in ("/.local/transferencias/fisica.zip", "/MediaPrivada/ensayo.png",
                 "/Webb/settings.py", "/secrets/.env", "/static/.env", "/img/.env"):
        exigir(consultar(ruta)[0] == 404, "Ruta privada expuesta.")
    exigir(consultar("/fisica-rm/")[0] == (200 if nueva else 404), "Aplicación inesperada.")
    exigir(consultar(admin)[0] == 403 and consultar("/", metodo="POST")[0] == 405, "Edición abierta.")
    for host, tls in ((DOMINIO, False), ("www." + DOMINIO, True)):
        estado, cabeceras, _ = consultar("/indice/?a=1", host, tls)
        exigir(estado == 301 and cabeceras["Location"] == "https://" + DOMINIO + "/indice/?a=1",
               "Redirección incorrecta.")


def conmutar(informe):
    from PIL import Image
    admin = reverse("admin:index")
    (TMP / "Media").mkdir(exist_ok=True)
    Image.new("RGB", (20, 20), "navy").save(TMP / "Media/ensayo.png")
    sp.run(["openssl", "req", "-x509", "-nodes", "-newkey", "rsa:2048", "-days", "1",
            "-subj", "/CN=" + DOMINIO, "-addext", f"subjectAltName=DNS:{DOMINIO},DNS:www.{DOMINIO}",
            "-keyout", "key.pem", "-out", "cert.pem"], cwd=TMP, stderr=sp.PIPE, check=True)
    (TMP / "nginx.conf").write_text("""
        daemon off;
        pid /tmp/nginx.pid;
        error_log stderr crit;
        events { worker_connections 128; }
        http {
            access_log off;
            include /etc/nginx/mime.types;
            client_body_temp_path /tmp/body;
            proxy_temp_path /tmp/proxy;
            fastcgi_temp_path /tmp/fastcgi;
            uwsgi_temp_path /tmp/uwsgi;
            scgi_temp_path /tmp/scgi;
            include /tmp/activo.conf;
        }
    """)
    orden = ["/opt/proxy/lib/ld-musl-x86_64.so.1", "--library-path", "/opt/proxy/lib:/opt/proxy/usr/lib",
             "/opt/proxy/nginx", "-p", "/tmp/", "-c", "/tmp/nginx.conf"]
    with ExitStack() as procesos:
        for version, interprete, raiz in (("anterior", PY38, ANTERIOR), ("nueva", sys.executable, NUEVA)):
            (TMP / (version + ".conf")).write_text(sitio(version, admin, prueba=True))
            ruta = TMP / (version + ".sock")
            gunicorn = [interprete, "-m", "gunicorn", "--workers", "1", "--timeout", "60",
                        "--bind", "unix:" + str(ruta), "--log-level", "error"]
            if version == "nueva":
                gunicorn.append("--no-control-socket")
            gunicorn.append("Webb.wsgi:application")
            procesos.enter_context(servicio(gunicorn, ruta, entorno(version, servidor=True), raiz))
        informe["https"] = []
        # Cambiar en bloque socket y estáticos. Solo manipular el enlace desechable del contenedor.
        for version in ("anterior", "nueva", "anterior"):
            temporal = TMP / "siguiente"
            temporal.symlink_to(TMP / (version + ".conf"))
            temporal.replace(TMP / "activo.conf")
            sp.run(orden + ["-t"], check=True, stderr=sp.PIPE)
            if not informe["https"]:
                proxy = procesos.enter_context(servicio(orden, TMP / "https.sock", entorno("nueva"), TMP))
            else:
                proxy.send_signal(signal.SIGHUP)
            comprobar_sitio(version, admin)
            informe["https"].append(version)

        if "sintetica" in sys.argv:
            # La operación normal solo se prueba con base inventada y sin credenciales.
            (TMP / "operacion.conf").write_text(sitio("nueva", admin, prueba=True, operacion=True))
            temporal.symlink_to(TMP / "operacion.conf")
            temporal.replace(TMP / "activo.conf")
            sp.run(orden + ["-t"], check=True, stderr=sp.PIPE)
            proxy.send_signal(signal.SIGHUP)
            login = reverse("admin:login")
            for _ in range(50):
                estado, cabeceras, _ = consultar(login)
                if estado == 200 and cabeceras.get("X-RM-Version") == "nueva":
                    break
                time.sleep(0.1)
            else:
                raise RuntimeError("No llegó el formulario de acceso.")
            exigir(cabeceras.get("Set-Cookie") and consultar(login, metodo="POST")[0] == 403,
                   "Revisar cookies y rechazo de POST sin CSRF.")
            informe["formulario_y_csrf"] = True


def ensayar(paquete, informe, paso, columnas, filas):
    with ZipFile(BytesIO(paquete)) as z:
        z.extractall(ANTERIOR)
    originales = filas(columnas())
    paso("dash")
    informe["dash"], informe["sin_default"] = dash()
    paso("django38")
    escrituras(informe)
    paso("nginx")
    conmutar(informe)
    paso("integridad")
    exigir(filas(columnas()) == originales, "El ensayo modificó filas.")
    exigir(dash() == (informe["dash"], informe["sin_default"]), "La prueba dejó cambios de esquema.")
    informe["filas_intactas"] = True
    informe["retorno_solo_lectura"] = not informe["anterior"]["alta"] or bool(informe["sin_default"])
    if "--compatibilidad" in sys.argv:
        exigir(not informe["retorno_solo_lectura"] and informe["anterior"]["altas_historicas"] == 40,
               "Falló la compatibilidad de las altas.")
