"""Aplicar una revisión comprobada. La transacción cubre SQL, los archivos requieren compensación."""

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZipFile

from django.db import connection, transaction
from django.utils import timezone

from ..models import BaseTransferencia, BloqueContenido, Capitulo, Experimento
from .exportador import carpeta_privada, leer_imagen, nombre_imagen
from .lector import cargar, exigir
from .manifiesto import CAMPOS, codificar, huella
from .simulacion import revisar


def bloquear_destino():
    """Impedir inserciones concurrentes en las cuatro tablas durante la comprobación.

    PostgreSQL permite seguir leyendo. En SQLite la transacción aborta si su
    instantánea deja de ser válida al intentar convertirla en escritura.
    """
    if connection.vendor == "postgresql":
        modelos = (Capitulo, Experimento, BloqueContenido, BaseTransferencia)
        nombres = ", ".join(connection.ops.quote_name(m._meta.db_table) for m in modelos)
        with connection.cursor() as cursor:
            cursor.execute(f"LOCK TABLE {nombres} IN SHARE ROW EXCLUSIVE MODE NOWAIT")
    else:
        exigir(connection.vendor == "sqlite", "Motor de base de datos no admitido.")


def almacenar_temporales(paquete, revision, temporal):
    """Preparar solo imágenes nuevas o sustituidas. Cada ruta final es exclusiva."""
    nuevas = {}
    with ZipFile(BytesIO(paquete)) as archivo:
        for uid, fila in revision.tablas["bloques"].items():
            nombre = fila["imagen"]
            if not nombre:
                continue
            actual = revision.destino["bloques"].get(uid)
            if actual and actual.imagen and nombre_imagen(leer_imagen(actual)) == nombre:
                continue
            if nombre not in nuevas:
                datos = archivo.read(nombre)
                exigir(nombre_imagen(datos) == nombre, "La imagen preparada no coincide.")
                relativa = f"fisicarm/{uuid4()}{Path(nombre).suffix}"
                (temporal / Path(relativa).name).write_bytes(datos)
                nuevas[nombre] = relativa
    return nuevas


def respaldar(revision, nuevas, operacion):
    """Guardar el estado anterior y el inventario antes de la primera escritura editorial."""
    carpeta = carpeta_privada() / f"respaldo-{operacion}"
    carpeta.mkdir(mode=0o700)
    (carpeta / "registros.json").write_bytes(revision.respaldo)
    originales = {}
    for bloque in revision.destino["bloques"].values():
        if bloque.imagen and bloque.imagen.name not in originales:
            datos = leer_imagen(bloque)
            nombre = nombre_imagen(datos)
            (carpeta / "imagenes").mkdir(exist_ok=True, mode=0o700)
            copia = carpeta / nombre
            copia.write_bytes(datos)
            exigir(copia.read_bytes() == datos, "Falló la comprobación del respaldo.")
            originales[bloque.imagen.name] = nombre
    exigir((carpeta / "registros.json").read_bytes() == revision.respaldo, "Respaldo incompleto.")
    diario = {
        "operacion": str(operacion), "revision": revision.codigo,
        "registros_sha256": huella(revision.respaldo), "originales": originales,
        "nuevas": nuevas, "informe": revision.informe,
    }
    (carpeta / "operacion.json").write_bytes(codificar(diario))
    return carpeta


def copiar_imagenes(temporal, nuevas, creadas):
    """Nunca reemplazar un archivo existente, ni siquiera en caso de colisión."""
    if not nuevas:
        return
    almacen = BloqueContenido._meta.get_field("imagen").storage
    raiz = Path(almacen.location).resolve()
    carpeta = raiz / "fisicarm"
    exigir(carpeta.resolve() == carpeta, "El directorio privado no puede ser un enlace.")
    carpeta.mkdir(mode=0o700, parents=True, exist_ok=True)
    for nombre, relativa in nuevas.items():
        destino = raiz / relativa
        with destino.open("xb") as salida:
            creadas.append(destino)
            salida.write((temporal / destino.name).read_bytes())
        destino.chmod(0o600)
        exigir(nombre_imagen(destino.read_bytes()) == nombre, "Copia de imagen incompleta.")


def guardar_registros(revision, nuevas, operacion):
    """Resolver las claves locales por UUID y confirmar la base en la misma transacción."""
    destino = revision.destino
    pendientes = revision.pendientes
    tocados = set()
    for grupo, modelo in (("capitulos", Capitulo), ("experimentos", Experimento),
                          ("bloques", BloqueContenido)):
        for uid, fila in revision.tablas[grupo].items():
            actual = destino[grupo].get(uid)
            valores = {k: fila[k] for k in CAMPOS[grupo]}
            resumen = huella(codificar(fila))
            if grupo == "bloques":
                cap = destino["capitulos"][fila["capitulo"]]
                valores["capitulo"] = cap
                valores["experimento"] = destino["experimentos"].get(fila["experimento"])
                if not fila["imagen"]:
                    valores["imagen"] = ""
                elif fila["imagen"] in nuevas:
                    valores["imagen"] = nuevas[fila["imagen"]]
            if uid in pendientes[grupo]:
                if actual is None:
                    # Los valores por defecto del modelo crean fichas y capítulos privados.
                    destino[grupo][uid] = modelo.objects.create(uuid=uid, **valores)
                else:
                    for atributo, valor in valores.items():
                        setattr(actual, atributo, valor)
                    actual.save()
                if grupo == "bloques":
                    tocados.add(cap.pk)
            if revision.base[grupo].get(uid) != resumen:
                BaseTransferencia.objects.update_or_create(
                    grupo=grupo, uuid=uid, defaults={"huella": resumen, "operacion": operacion})
    # El editor de Admin detectará que su versión anterior del capítulo ha caducado.
    if tocados:
        Capitulo.objects.filter(pk__in=tocados).update(actualizado=timezone.now())


def aplicar(ruta, codigo):
    """Confirmar un informe sin anidar la operación en otra transacción."""
    exigir(codigo, "Falta el código de revisión de --simular.")
    exigir(not connection.in_atomic_block and connection.get_autocommit(),
           "La aplicación requiere una transacción independiente.")
    paquete = cargar(ruta)
    operacion = uuid4()
    creadas = []
    respaldo = None
    try:
        with transaction.atomic(durable=True):
            exigir(BaseTransferencia._meta.db_table in connection.introspection.table_names(),
                   "Falta la migración 0009 de Física RM en el destino.")
            bloquear_destino()
            revision = revisar(paquete)
            exigir(revision.codigo == codigo, "Cambió el ZIP o el destino. Vuelve a simular.")
            exigir(not revision.conflictos, "Hay conflictos pendientes. No se puede aplicar.")
            if not any(revision.pendientes.values()) and revision.base_completa:
                return None
            with TemporaryDirectory(dir=carpeta_privada()) as directorio:
                temporal = Path(directorio)
                nuevas = almacenar_temporales(paquete, revision, temporal)
                respaldo = respaldar(revision, nuevas, operacion)
                guardar_registros(revision, nuevas, operacion)
                copiar_imagenes(temporal, nuevas, creadas)
                # Comprobar también las imágenes en su ubicación definitiva,
                # mientras aún es posible revertir todos los registros.
                final = revisar(paquete)
                exigir(not final.conflictos and not any(final.pendientes.values()) and final.base_completa,
                       "La comprobación final difiere del paquete.")
    except BaseException:
        # Si el servidor perdió la conexión en COMMIT, no borrar una figura
        # posiblemente confirmada. El diario permite resolver un estado incierto.
        if creadas and not BaseTransferencia.objects.filter(operacion=operacion).exists():
            for ruta_nueva in creadas:
                ruta_nueva.unlink(missing_ok=True)
        raise
    return respaldo
