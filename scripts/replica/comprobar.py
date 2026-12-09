"""Verificar el recorrido HTTP real dentro de la red de ensayo."""
from hashlib import sha256
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

import django
import gunicorn


def leer(ruta, esperado=200):
    # La URL de destino es fija. El ensayo no recibe una dirección de producción.
    try:
        respuesta = urlopen("http://proxy:8080" + ruta, timeout=10)
    except HTTPError as error:
        respuesta = error
    with respuesta:
        if respuesta.status != esperado:
            raise RuntimeError(f"{ruta} devolvió {respuesta.status}, se esperaba {esperado}")
        return respuesta.read(), respuesta.headers.get_content_type()


print("Python", sys.version.split()[0], "Django", django.get_version(), "Gunicorn", gunicorn.__version__)
for intento in range(20):
    try:
        portada, _ = leer("/")
        break
    except (URLError, RuntimeError):
        if intento == 19:
            raise
        time.sleep(1)

for ruta in ("/indice/", "/buscadorrx/", "/contacto/", "/algoritmosdiagnosticos/TIRADS/",
             "/algoritmosdiagnosticos/ORADS/", "/post-radiologymodels/", "/Pensamiento_base/"):
    leer(ruta)
for ruta in ("/fisica-rm/", "/MediaPrivada/ensayo.png", "/.local/transferencias/ensayo.zip",
             "/Webb/settings.py", "/secrets/.env"):
    leer(ruta, 404)
for recurso, tipos in (("/static/assets/css/radiologymodels-v1.css", ("text/css",)),
                       ("/static/radiologymodels-v1.js", ("application/javascript", "text/javascript")),
                       ("/img/ensayo.png", ("image/png",))):
    contenido, tipo = leer(recurso)
    archivo = Path("/recursos/Media/ensayo.png" if recurso.startswith("/img/") else recurso[1:])
    if tipo not in tipos or sha256(contenido).digest() != sha256(archivo.read_bytes()).digest():
        raise RuntimeError("Recurso incorrecto: " + recurso)
    if recurso.startswith("/static/") and recurso.encode() not in portada:
        raise RuntimeError("La portada no enlaza " + recurso)
print("HTTP verificado: ocho páginas, cinco rutas no públicas y tres recursos.")
