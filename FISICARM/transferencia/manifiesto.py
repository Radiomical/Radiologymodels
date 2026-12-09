"""Formato v1. Las huellas identifican contenido, no acreditan quién lo envió."""

import hashlib
import json
from zipfile import ZipInfo

FORMATO = "fisicarm"
VERSION = 1

# La misma lista sirve para escribir el paquete, validar sus claves y calcular
# la huella del destino. Nunca incluye el estado de publicación ni la PK local.
CAMPOS = {
    "capitulos": ("titulo", "slug", "subtitulo", "resumen", "autor", "fuente_editorial", "orden"),
    "bloques": ("orden", "tipo", "contenido", "texto_alternativo", "leyenda"),
    "experimentos": ("nombre", "slug", "descripcion", "modulo"),
}


def registro(grupo, objeto, imagen=None):
    """Representación editorial v1 compartida por exportación y simulación."""
    fila = {clave: getattr(objeto, clave) for clave in CAMPOS[grupo]}
    fila["uuid"] = str(objeto.uuid)
    if grupo == "bloques":
        fila.update(capitulo=str(objeto.capitulo.uuid), imagen=imagen,
                    experimento=str(objeto.experimento.uuid) if objeto.experimento_id else None)
    return fila


def codificar(datos):
    """JSON estable entre instalaciones, sin depender del orden de las claves."""
    return json.dumps(datos, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def huella(datos):
    return hashlib.sha256(datos).hexdigest()


def guardar(archivo, nombre, datos):
    """ZipInfo fija la fecha y evita introducir rutas o permisos del equipo local."""
    entrada = ZipInfo(nombre)
    entrada.create_system = 3
    entrada.external_attr = 0o600 << 16
    archivo.writestr(entrada, datos)
    return {"ruta": nombre, "bytes": len(datos), "sha256": huella(datos)}


def cerrar_manifiesto(archivo, colecciones, imagenes):
    """Guardar índices por UUID para contrastar cada registro con una base común."""
    ficheros = []
    registros = {}
    for grupo, filas in colecciones.items():
        ficheros.append(guardar(archivo, grupo + ".json", codificar(filas)))
        registros[grupo] = {fila["uuid"]: huella(codificar(fila)) for fila in filas}

    # Exportar no confirma una importación. Solo el destino podrá reconocer una
    # revisión como base común después de aplicar con éxito el paquete.
    manifiesto = {
        "formato": FORMATO, "version": VERSION, "algoritmo": "sha256",
        "registros": registros, "archivos": ficheros + sorted(imagenes, key=lambda x: x["ruta"]),
    }
    guardar(archivo, "manifiesto.json", codificar(manifiesto))
    return manifiesto
