"""Comprobar el despliegue de Física RM desde fuera, sin sesión ni acceso a Django."""

import argparse
from hashlib import sha256
from http.client import HTTPSConnection
import json
from pathlib import Path
import re
import time


CSS = "/static/assets/css/radiologymodels-v1.css"
INICIO = "/fisica-rm/"
LAB = INICIO + "laboratorio/"


def obtener(conexion, ruta, tipo):
    """Usar una conexión al dominio propio y rechazar redirecciones y páginas de error."""
    conexion.request("GET", ruta, headers={"User-Agent": "RadiologyModels/1.0 (revision del sitio)"})
    respuesta = conexion.getresponse()
    datos = respuesta.read()
    mime = respuesta.headers.get_content_type()
    if respuesta.status != 200 or not datos or not re.fullmatch(tipo, mime):
        raise RuntimeError(f"{ruta} HTTP {respuesta.status}, {mime}, {len(datos)} bytes")
    return datos, respuesta.getheader("CF-Cache-Status", "sin indicador")


def comprobar_css(conexion, huellas):
    """Un parámetro nuevo es un control independiente. La URL habitual también debe pasar."""
    correctas = []
    for sufijo in ("", f"?revision={time.time_ns()}"):
        datos, estado = obtener(conexion, CSS + sufijo, "text/css")
        coincide = sha256(datos).hexdigest() == huellas[CSS[1:]]
        correctas.append(coincide)
        print("CSS de control" if sufijo else "CSS habitual", estado, len(datos), "bytes, coincide", coincide)
    return all(correctas)


def comprobar_sitio(conexion, huellas):
    """Recorrer una vez cada URL pública enlazada por las plantillas del despliegue."""
    figuras, recursos = set(), set()

    def pagina(ruta):
        datos, _ = obtener(conexion, ruta, "text/html")
        html = datos.decode("utf-8")
        # Solo se siguen rutas internas de las familias previstas, nunca enlaces editoriales externos.
        figuras.update(re.findall(r'<img\b[^>]*\bsrc="(/fisica-rm/figuras/[0-9a-f-]{36}/)"', html))
        recursos.update(re.findall(r'(?:src|href)="(/static/fisicarm/[\w/-]+\.(?:css|js))"', html))
        return html

    for ruta in ("/", "/indice/", INICIO, LAB):
        html = pagina(ruta)
        if f'href="{CSS}"' not in html:
            raise RuntimeError(f"Revisar el enlace al CSS compartido en {ruta}")
        if ruta in (INICIO, LAB):
            prefijo = INICIO + "capitulos/" if ruta == INICIO else LAB
            enlaces = set(re.findall(r'href="(' + prefijo + r'[\w-]+/)"', html))
            for enlace in sorted(enlaces):
                detalle = pagina(enlace)
                marca = 'class="rm-cabecera"' if ruta == INICIO else 'class="rm-sim'
                if marca not in detalle or (ruta == LAB and 'type="module"' not in detalle):
                    raise RuntimeError(f"Falta contenido en {enlace}")
            print(prefijo, len(enlaces), "páginas verificadas")
            # Referencia de esta publicación. El capítulo de prueba no forma parte del curso.
            if len(enlaces) != (15 if ruta == INICIO else 34) or INICIO + "capitulos/prueba-de-ddicion/" in enlaces:
                raise RuntimeError("Revisar la selección publicada en el índice")

    for ruta in sorted(recursos):
        datos, _ = obtener(conexion, ruta, r"text/css|(?:text|application)/javascript")
        if sha256(datos).hexdigest() != huellas.get(ruta[1:]):
            raise RuntimeError(f"El recurso difiere del paquete en {ruta}")
    print(len(recursos), "recursos CSS y JS de Física RM coinciden con el paquete")
    for ruta in sorted(figuras):
        obtener(conexion, ruta, "image/.+")
    print(len(figuras), "figuras distintas accesibles")
    if len(figuras) != 88:
        raise RuntimeError("Revisar el número de figuras frente a la publicación inicial")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifiesto", type=Path, help="Manifiesto JSON del paquete desplegado")
    parser.add_argument("--solo-css", action="store_true", help="Repetir únicamente las dos consultas de caché")
    args = parser.parse_args()
    huellas = json.loads(args.manifiesto.read_text(encoding="utf-8"))["archivos"]
    conexion = HTTPSConnection("radiologymodels.com", timeout=20)
    try:
        vigente = comprobar_css(conexion, huellas)
        if not args.solo_css:
            comprobar_sitio(conexion, huellas)
        if not vigente:
            raise SystemExit("Pendiente de renovar o revisar el CSS compartido.")
    finally:
        conexion.close()


if __name__ == "__main__":
    main()
