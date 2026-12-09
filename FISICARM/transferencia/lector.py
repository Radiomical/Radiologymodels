"""Validar el ZIP v1 en memoria, sin extraer archivos ni consultar el destino."""

import json
import re
import stat
from io import BytesIO
from pathlib import Path
from uuid import UUID
from zipfile import ZIP_STORED, ZipFile

from django.core.exceptions import ValidationError

from ..lectura import validar_ecuacion, validar_fragmento, validar_tabla
from ..models import BloqueContenido, Capitulo, Experimento
from ..modulos import resolver
from .exportador import nombre_imagen
from .manifiesto import CAMPOS, FORMATO, VERSION, codificar, huella

MODELOS = {"capitulos": Capitulo, "bloques": BloqueContenido, "experimentos": Experimento}
JSON = {grupo + ".json" for grupo in CAMPOS} | {"manifiesto.json"}
FIGURA = re.compile(r"imagenes/[0-9a-f]{64}\.(png|jpg)")
# Límites locales de lectura, antes de reservar memoria para los datos.
MIB = 1024 * 1024
MAX_PAQUETE = 256 * MIB
MAX_ARCHIVO = 32 * MIB


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def leer_json(datos):
    valor = json.loads(datos.decode("utf-8"))
    # El exportador v1 produce JSON canónico. La comparación también descubre
    # claves duplicadas que el decodificador normal conservaría una sola vez.
    exigir(codificar(valor) == datos, "JSON no canónico o con claves repetidas.")
    return valor


def validar_bloque(fila):
    tipo = fila["tipo"]
    imagen, ficha = fila["imagen"], fila["experimento"]
    exigir(isinstance(fila["capitulo"], str), "Capítulo inválido.")
    for referencia, esperado in ((imagen, "imagen"), (ficha, "experimento")):
        if tipo == esperado:
            exigir(isinstance(referencia, str) and referencia, "Falta la referencia del bloque.")
        else:
            exigir(referencia is None, "Referencia incompatible con el tipo de bloque.")
    if tipo in ("imagen", "experimento"):
        exigir(not fila["contenido"], "Contenido inesperado en una figura o experimento.")
        return
    raiz = validar_fragmento(fila["contenido"])
    # El Word conserva algunos separadores como <p><hr/></p>. Tienen contenido
    # visual aunque itertext() no devuelva ningún carácter.
    separador = tipo == "texto" and raiz.find(".//hr") is not None
    exigir("".join(raiz.itertext()).strip() or separador, "Bloque de texto vacío.")
    if tipo in ("ecuacion", "tabla"):
        etiqueta = "p" if tipo == "ecuacion" else "table"
        exigir(len(raiz) == 1 and raiz[0].tag == etiqueta, "Estructura de bloque incompatible.")
        if tipo == "ecuacion":
            validar_ecuacion(raiz[0])
        else:
            validar_tabla(raiz[0])


def validar_fila(grupo, fila):
    claves = set(CAMPOS[grupo]) | {"uuid"}
    if grupo == "bloques":
        claves.update(("capitulo", "imagen", "experimento"))
    exigir(isinstance(fila, dict) and set(fila) == claves, f"Campos inesperados en {grupo}.")
    uid = fila["uuid"]
    exigir(isinstance(uid, str) and str(UUID(uid)) == uid, "UUID inválido.")
    for campo in CAMPOS[grupo]:
        valor = fila[campo]
        if campo == "orden":
            exigir(type(valor) is int and 0 <= valor < 2**31, "Orden inválido.")
        else:
            exigir(isinstance(valor, str) and "\x00" not in valor, "Texto inválido.")
        # Validar longitud, slug y opciones sin invocar unicidad ni consultar FK.
        MODELOS[grupo]._meta.get_field(campo).clean(valor, None)
    if grupo == "experimentos":
        exigir(resolver(fila["modulo"]), f"Módulo no disponible para {uid}.")
    elif grupo == "bloques":
        validar_bloque(fila)


def validar_relaciones(tablas, imagenes):
    exigir(tablas["capitulos"], "La selección está vacía.")
    for grupo, claves in (("capitulos", ("slug",)), ("experimentos", ("slug", "modulo"))):
        filas = tablas[grupo].values()
        for clave in claves:
            exigir(len({r[clave] for r in filas}) == len(filas), f"Colisión de {clave} en {grupo}.")
    bloques = tablas["bloques"].values()
    posiciones = {(b["capitulo"], b["orden"]) for b in bloques}
    exigir(len(posiciones) == len(bloques), "Posición de bloque repetida.")
    exigir(all(b["capitulo"] in tablas["capitulos"] for b in bloques), "Capítulo ausente.")
    exigir({b["experimento"] for b in bloques if b["experimento"]} == set(tablas["experimentos"]),
           "Ficha ausente o sin vínculo.")
    exigir({b["imagen"] for b in bloques if b["imagen"]} == imagenes,
           "Imagen ausente o sin vínculo.")


def cargar(ruta):
    """Conservar los mismos bytes para validar, revisar y copiar, aunque cambie la ruta."""
    ruta = Path(ruta)
    exigir(ruta.is_file() and ruta.stat().st_size <= MAX_PAQUETE, "ZIP ausente o demasiado grande.")
    with ruta.open("rb") as origen:
        datos = origen.read(MAX_PAQUETE + 1)
    exigir(len(datos) <= MAX_PAQUETE, "ZIP demasiado grande.")
    return datos


def validar_paquete(paquete):
    """Devolver tablas indexadas por UUID solo si el paquete completo es coherente."""
    with ZipFile(BytesIO(paquete)) as archivo:
        nombres = set()
        for entrada in archivo.infolist():
            nombre = entrada.filename
            exigir(nombre == entrada.orig_filename and (nombre in JSON or FIGURA.fullmatch(nombre)),
                   "Ruta no permitida en el ZIP.")
            exigir(nombre not in nombres, "Entrada duplicada en el ZIP.")
            exigir(stat.S_IFMT(entrada.external_attr >> 16) in (0, stat.S_IFREG)
                   and entrada.compress_type == ZIP_STORED and not entrada.flag_bits & 1
                   and entrada.file_size == entrada.compress_size <= MAX_ARCHIVO,
                   "Entrada incompatible o demasiado grande.")
            nombres.add(nombre)
        exigir(JSON <= nombres, "Falta un JSON obligatorio.")
        indice = leer_json(archivo.read("manifiesto.json"))
        exigir(isinstance(indice, dict) and set(indice) == {
            "formato", "version", "algoritmo", "archivos", "registros"
        }, "Manifiesto inválido.")
        exigir(indice["formato"] == FORMATO and type(indice["version"]) is int
               and indice["version"] == VERSION and indice["algoritmo"] == "sha256",
               "Formato, versión o algoritmo incompatible.")
        pendientes = nombres - {"manifiesto.json"}
        exigir(isinstance(indice["archivos"], list), "Lista de archivos inválida.")
        tablas, huellas = {}, {}
        vistos = set()
        for meta in indice["archivos"]:
            exigir(isinstance(meta, dict) and set(meta) == {"ruta", "bytes", "sha256"}
                   and isinstance(meta["ruta"], str) and meta["ruta"] in pendientes,
                   "Archivo ausente, repetido o no declarado.")
            nombre = meta["ruta"]
            pendientes.remove(nombre)
            datos = archivo.read(nombre)
            exigir(type(meta["bytes"]) is int and len(datos) == meta["bytes"]
                   and huella(datos) == meta["sha256"], f"Tamaño o SHA-256 incorrecto en {nombre}.")
            if nombre not in JSON:
                exigir(nombre_imagen(datos) == nombre, "La figura no coincide con su nombre.")
                continue
            grupo = nombre.removesuffix(".json")
            filas = leer_json(datos)
            exigir(isinstance(filas, list), f"Se esperaba una lista en {nombre}.")
            tablas[grupo], huellas[grupo] = {}, {}
            for fila in filas:
                try:
                    validar_fila(grupo, fila)
                except ValidationError as error:
                    raise ValueError(f"Revisa los campos de {grupo} en la fila {len(tablas[grupo]) + 1}.") from error
                except ValueError as error:
                    raise ValueError(f"{grupo}, fila {len(tablas[grupo]) + 1}. {error}") from error
                uid = fila["uuid"]
                exigir(uid not in vistos, f"UUID duplicado en {grupo}.")
                vistos.add(uid)
                tablas[grupo][uid] = fila
                huellas[grupo][uid] = huella(codificar(fila))
        exigir(not pendientes, "Hay archivos fuera del manifiesto.")
        exigir(indice["registros"] == huellas, "Las huellas de los registros no coinciden.")
        validar_relaciones(tablas, nombres - JSON)
        return tablas
