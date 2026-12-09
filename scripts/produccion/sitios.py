"""Generar ambos sitios en una carpeta nueva. Nunca instalar, enlazar ni recargar."""
import argparse
from pathlib import Path
import re

DOMINIO = "radiologymodels.com"


def sitio(version, admin, prueba=False, operacion=False, usuario=None):
    if version not in ("anterior", "nueva") or not re.fullmatch(r"/[a-zA-Z0-9_-]+/", admin):
        raise ValueError("Versión o ruta administrativa inesperada.")
    anterior = version == "anterior"
    if operacion and anterior:
        raise ValueError("El retorno histórico requiere mantener la edición cerrada.")
    if prueba:
        tls = "ssl_certificate /tmp/cert.pem; ssl_certificate_key /tmp/key.pem;"
        recursos = "/tmp/anterior/static" if anterior else "/tmp/static"
        medios = "/tmp/Media"
        socket = f"/tmp/{version}.sock"
    else:
        if not usuario or not re.fullmatch(r"[a-z_][a-z0-9_-]*", usuario):
            raise ValueError("Nombre de usuario Linux incorrecto.")
        tls = """ssl_certificate /etc/letsencrypt/live/radiologymodels.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/radiologymodels.com/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;"""
        recursos = f"/home/{usuario}/webpage/static" if anterior else "/var/www/radiologymodels-rm/static"
        medios = f"/home/{usuario}/webpage/Media"
        socket = "/run/gunicorn.sock" if anterior else "/run/gunicorn-rm/web.sock"
    texto = Path(__file__).with_name("sitio.conf.in").read_text(encoding="utf-8")
    valores = dict(HTTP="unix:/tmp/http.sock" if prueba else "80",
                   HTTPS="unix:/tmp/https.sock" if prueba else "443", TLS=tls,
                   STATIC=recursos, MEDIA=medios, SOCKET=socket, VERSION=version)
    if operacion:
        valores.update(PERFIL="Candidata en operación normal. Requiere autorización independiente.",
                       METODOS="", PANEL="", SESION="")
    else:
        valores.update(PERFIL="Perfil de transición con edición cerrada. Se genera una configuración por versión.",
                       METODOS="""# Limitar operaciones durante la comprobación. El rol de la aplicación también debe ser de lectura.
    if ($request_method !~ ^(GET|HEAD)$) { return 405; }""",
                       PANEL=f"location ^~ {admin} {{ return 403; }}",
                       SESION='''proxy_set_header Cookie "";
        proxy_set_header Authorization "";
        proxy_hide_header Set-Cookie;''')
    for nombre, valor in valores.items():
        texto = texto.replace(f"@{nombre}@", valor)
    if "@" in texto:
        raise ValueError("Plantilla incompleta.")
    return "\n".join(l.rstrip() for l in texto.splitlines()) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path)
    parser.add_argument("--usuario", required=True, help="Propietario de la web en la VM")
    args = parser.parse_args()
    import os
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    os.environ["DJANGO_SETTINGS_MODULE"] = "Webb.settings_test"
    import django
    django.setup()
    from django.urls import reverse
    raiz = Path(__file__).resolve().parents[2] / ".local"
    if args.destino.resolve().parent != raiz.resolve():
        parser.error("Elegir una carpeta nueva dentro de .local.")
    args.destino.mkdir(mode=0o700)
    for version in ("anterior", "nueva"):
        (args.destino / (version + ".conf")).write_bytes(sitio(version, reverse("admin:index"), usuario=args.usuario).encode())
    # No mezclar el perfil de operación con los dos sitios de la ventana de transición.
    normal = args.destino / "operacion"
    normal.mkdir(mode=0o700)
    (normal / "nueva.conf").write_bytes(sitio("nueva", reverse("admin:index"), operacion=True, usuario=args.usuario).encode())
    # Conservar separado el complemento de systemd. No aplicar permisos en la VM desde aquí.
    complemento = Path(__file__).with_name("archivos.conf.in").read_text(encoding="utf-8")
    (normal / "archivos.conf").write_bytes(complemento.replace("@HOME@", "/home/" + args.usuario).encode())
    (args.destino / "dominio").write_bytes((DOMINIO + "\n").encode())
    print("Sitios preparados para revisión local. No se ha modificado Nginx.")
