"""Verificar el recorrido HTTP real dentro de la red de ensayo."""
from base64 import b64encode
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

import django
import gunicorn

rutas = {}
paginas = {}


def leer(ruta, esperado=200):
    # La URL de destino es fija. El ensayo no recibe una dirección de producción.
    try:
        respuesta = urlopen("http://proxy:8080" + ruta, timeout=10)
    except HTTPError as error:
        respuesta = error
    with respuesta:
        if respuesta.status != esperado:
            raise RuntimeError(f"{ruta} devolvió {respuesta.status}, se esperaba {esperado}")
        contenido = respuesta.read()
        tipo = respuesta.headers.get_content_type()
        # Django genera un token distinto por formulario. Conservar todo el resto del HTML.
        if tipo == "text/html":
            contenido = re.sub(rb'(name="csrfmiddlewaretoken" value=")[^"]+(")', rb'\1TOKEN\2', contenido)
        rutas[ruta] = dict(estado=respuesta.status, tipo=tipo, sha256=sha256(contenido).hexdigest())
        return contenido, tipo


for intento in range(20):
    try:
        portada, _ = leer("/")
        break
    except (URLError, RuntimeError):
        if intento == 19:
            raise
        time.sleep(1)

paginas["inicio"] = dict(ruta="/", html=portada.decode())
for clave, ruta in (("indice", "/indice/"), ("buscadorrx", "/buscadorrx/"), ("contacto", "/contacto/"),
                    ("tirads", "/algoritmosdiagnosticos/TIRADS/"), ("orads", "/algoritmosdiagnosticos/ORADS/"),
                    ("portal", "/post-radiologymodels/"), ("pensamiento", "/Pensamiento_base/")):
    paginas[clave] = dict(ruta=ruta, html=leer(ruta)[0].decode())
if os.environ.get("ENSAYO_FISICA") == "1":
    if b'href="/fisica-rm/"' not in portada:
        raise RuntimeError("La navegación no contiene el enlace a Física RM.")
    for clave, ruta in (("fisica", "/fisica-rm/"), ("laboratorio", "/fisica-rm/laboratorio/")):
        paginas[clave] = dict(ruta=ruta, html=leer(ruta)[0].decode())
else:
    leer("/fisica-rm/", 404)
for ruta in ("/MediaPrivada/ensayo.png", "/.local/transferencias/ensayo.zip",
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
    if recurso == "/img/ensayo.png":
        paginas["pensamiento"]["imagen"] = b64encode(contenido).decode()

# El lanzador recoge la salida estándar del contenedor sin publicar puertos.
print(json.dumps(dict(python=sys.version.split()[0], django=django.get_version(), gunicorn=gunicorn.__version__,
                      rutas=rutas, paginas=paginas, pruebas=json.loads(Path("/tmp/pruebas.json").read_text()))))
