"""Exportación selectiva de contenido. El origen solo se consulta."""

from io import BytesIO
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZipFile

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Prefetch
from PIL import Image

from ..lectura import validar_fragmento
from ..models import BloqueContenido, Capitulo
from ..modulos import resolver
from .manifiesto import cerrar_manifiesto, guardar, huella


def carpeta_privada():
    """Impedir que un enlace local redirija los paquetes hacia un directorio público."""
    raiz = Path(settings.BASE_DIR).resolve()
    destino = raiz / ".local" / "transferencias"
    if destino.resolve() != destino:
        raise ValueError("La carpeta de transferencia debe permanecer dentro de .local.")
    for publica in (settings.MEDIA_ROOT, settings.STATIC_ROOT, *settings.STATICFILES_DIRS):
        if publica and destino.is_relative_to(Path(publica).resolve()):
            raise ValueError("No se pueden guardar paquetes en una ruta pública.")
    destino.mkdir(parents=True, exist_ok=True, mode=0o700)
    return destino


def incluir_imagen(archivo, bloque, imagenes):
    """Copiar los bytes originales una sola vez, aunque se repita la figura."""
    nombre = bloque.imagen.name
    partes = PurePosixPath(nombre).parts
    # El editor guarda figuras en fisicarm/ y el Word añade el UUID del capítulo.
    if (len(partes) not in (2, 3) or partes[0] != "fisicarm" or ".." in partes
            or "\\" in nombre or ":" in nombre or PurePosixPath(nombre).as_posix() != nombre
            or (len(partes) == 3 and partes[1] != str(bloque.capitulo.uuid))):
        raise ValueError(f"Ruta de figura no permitida en el bloque {bloque.uuid}.")

    raiz = Path(bloque.imagen.storage.location).resolve()
    ruta = raiz / nombre
    if ruta.resolve() != ruta or not ruta.is_file():
        raise ValueError(f"Figura ausente o fuera del almacén privado en el bloque {bloque.uuid}.")
    datos = ruta.read_bytes()
    with Image.open(BytesIO(datos), formats=("PNG", "JPEG")) as figura:
        extension = {"PNG": "png", "JPEG": "jpg"}[figura.format]
        figura.verify()
    # En JPEG la cabecera puede ser válida aunque falte parte de los píxeles.
    with Image.open(BytesIO(datos), formats=("PNG", "JPEG")) as figura:
        figura.load()

    # El nombre depende de los bytes y no de la ruta que asigne el destino.
    relativa = f"imagenes/{huella(datos)}.{extension}"
    if relativa not in imagenes:
        imagenes[relativa] = guardar(archivo, relativa, datos)
    return relativa


def seleccion(ids):
    """Los números de fila solo sirven para seleccionar en el origen."""
    if not ids or any(not 0 < i < 2**63 for i in ids) or len(set(ids)) != len(ids):
        raise ValueError("Indica identificadores locales positivos sin repetir.")
    bloques = BloqueContenido.objects.select_related("experimento").order_by("orden")
    consulta = Capitulo.objects.filter(pk__in=ids).order_by("orden", "uuid")
    capitulos = list(consulta.prefetch_related(Prefetch("bloques", queryset=bloques)))
    faltan = set(ids) - {cap.pk for cap in capitulos}
    if faltan:
        raise ValueError("Capítulos inexistentes: " + ", ".join(map(str, sorted(faltan))))
    return capitulos


def escribir(archivo, capitulos):
    """Usar listas explícitas de campos para excluir claves locales y publicación."""
    fichas, imagenes = {}, {}
    temas, bloques = [], []
    for cap in capitulos:
        temas.append({
            "uuid": str(cap.uuid), "titulo": cap.titulo, "slug": cap.slug,
            "subtitulo": cap.subtitulo, "resumen": cap.resumen, "autor": cap.autor,
            "fuente_editorial": cap.fuente_editorial, "orden": cap.orden,
        })
        for bloque in cap.bloques.all():
            # Comprobar el HTML y MathML sin volver a serializarlos. Así se
            # conserva incluso el espaciado de las fórmulas del documento.
            if bloque.contenido:
                try:
                    validar_fragmento(bloque.contenido)
                except ValidationError as error:
                    raise ValueError(f"Contenido no permitido en el bloque {bloque.uuid}.") from error
            if (bloque.tipo == bloque.Tipo.IMAGEN) != bool(bloque.imagen):
                raise ValueError(f"Figura incoherente en el bloque {bloque.uuid}.")
            imagen = incluir_imagen(archivo, bloque, imagenes) if bloque.imagen else None
            ficha = bloque.experimento
            clave = str(ficha.uuid) if ficha else None
            if ficha and clave not in fichas:
                if not resolver(ficha.modulo):
                    raise ValueError(f"Módulo no disponible para la ficha {clave}.")
                fichas[clave] = {
                    "uuid": clave, "nombre": ficha.nombre, "slug": ficha.slug,
                    "descripcion": ficha.descripcion, "modulo": ficha.modulo,
                }
            bloques.append({
                "uuid": str(bloque.uuid), "capitulo": str(cap.uuid), "orden": bloque.orden,
                "tipo": bloque.tipo, "contenido": bloque.contenido, "imagen": imagen,
                "texto_alternativo": bloque.texto_alternativo, "leyenda": bloque.leyenda,
                "experimento": clave,
            })
    colecciones = {"capitulos": temas, "bloques": bloques, "experimentos": list(fichas.values())}
    return cerrar_manifiesto(archivo, colecciones, list(imagenes.values()))


def exportar(ids):
    """Entregar un ZIP completo o eliminar únicamente los temporales de este intento."""
    with transaction.atomic():
        capitulos = seleccion(ids)
    carpeta = carpeta_privada()
    # Trabajar en el mismo volumen permite hacer visible el paquete de una vez.
    with TemporaryDirectory(dir=carpeta) as temporal:
        provisional = Path(temporal) / "contenido.zip"
        with ZipFile(provisional, "x") as archivo:
            manifiesto = escribir(archivo, capitulos)
        provisional.chmod(0o600)
        etiqueta = "-".join(str(cap.pk) for cap in capitulos[:5])
        if len(capitulos) > 5:
            etiqueta += "-otros"
        destino = carpeta / f"fisicarm-{etiqueta}-{uuid4()}.zip"
        provisional.rename(destino)
    return destino, manifiesto
