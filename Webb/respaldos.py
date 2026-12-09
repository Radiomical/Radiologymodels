"""Respaldo de artículos. Los vídeos grandes nunca se incluyen en el JSON de SQLite."""
import base64
import hashlib
import re
from pathlib import Path
from tempfile import NamedTemporaryFile

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

MAX_ARCHIVOS = 16 * 1024 * 1024
BLOQUE = 1024 * 1024


def inventariar(obj):
    """Descubrir todos los FileField, también los adicionales, sin escribir en la vista previa."""
    archivos = {}
    restante = MAX_ARCHIVOS
    for campo in obj._meta.fields:
        if not isinstance(campo, models.FileField):
            continue
        recurso = getattr(obj, campo.name)
        if not recurso:
            continue
        try:
            tamano = recurso.size
            digest = hashlib.sha256()
            partes = []
            leidos = 0
            with recurso.storage.open(recurso.name, "rb") as fichero:
                for bloque in iter(lambda: fichero.read(BLOQUE), b""):
                    leidos += len(bloque)
                    if leidos > tamano:
                        raise ValidationError("El archivo cambió durante la revisión.")
                    digest.update(bloque)
                    if tamano <= restante:
                        partes.append(bloque)
            if leidos != tamano:
                raise ValidationError("No se pudo leer el archivo completo.")
        except (OSError, ValueError) as error:
            raise ValidationError("No se pudo leer un archivo asociado.") from error
        datos = {"ruta": recurso.name, "bytes": tamano, "sha256": digest.hexdigest()}
        if tamano <= restante:
            datos["base64"] = base64.b64encode(b"".join(partes)).decode("ascii")
            restante -= tamano
        else:
            datos["privado"] = digest.hexdigest()
        archivos[campo.name] = datos
    return archivos


def relaciones(obj):
    """Guardar las claves de los vínculos sin modificar las entradas relacionadas."""
    return {f.name: list(getattr(obj, f.name).order_by("pk").values_list("pk", flat=True))
            for f in obj._meta.many_to_many}


def carpeta():
    ruta = Path(settings.RESPALDOS_ARTICULOS).resolve()
    for publica in (settings.MEDIA_ROOT, settings.STATIC_ROOT, *settings.STATICFILES_DIRS):
        if publica and ruta.is_relative_to(Path(publica).resolve()):
            raise ValidationError("La carpeta de copias debe quedar fuera de los directorios públicos.")
    return ruta


def comprobar(ruta, datos):
    with ruta.open("rb") as archivo:
        digest = hashlib.sha256()
        for bloque in iter(lambda: archivo.read(BLOQUE), b""):
            digest.update(bloque)
    if digest.hexdigest() != datos["sha256"] or ruta.stat().st_size != datos["bytes"]:
        raise ValidationError("La copia privada no coincide con la huella prevista.")


def respaldar(obj, archivos, solo_verificar=False):
    """Publicar por huella tras verificar. Un mismo archivo se guarda una sola vez."""
    for nombre, datos in archivos.items():
        if "privado" not in datos:
            continue
        raiz = carpeta()
        if not re.fullmatch("[0-9a-f]{64}", datos["sha256"]):
            raise ValidationError("Huella de archivo inválida.")
        destino = raiz / datos["sha256"]
        if destino.parent != raiz or destino.is_symlink() or datos["privado"] != destino.name:
            raise ValidationError("Referencia de copia inválida.")
        try:
            if solo_verificar or destino.exists():
                comprobar(destino, datos)
                continue
            raiz.mkdir(parents=True, mode=0o700, exist_ok=True)
            recurso = getattr(obj, nombre)
            temporal = None
            try:
                with NamedTemporaryFile(dir=raiz, delete=False) as salida:
                    temporal = Path(salida.name)
                    with recurso.storage.open(recurso.name, "rb") as origen:
                        for bloque in iter(lambda: origen.read(BLOQUE), b""):
                            salida.write(bloque)
                comprobar(temporal, datos)
                # El nombre depende de los bytes. Una transacción fallida puede dejar
                # una copia íntegra reutilizable, nunca un registro apuntando a medias.
                temporal.replace(destino)
            finally:
                if temporal is not None:
                    temporal.unlink(missing_ok=True)
        except OSError as error:
            raise ValidationError("No se pudo guardar o verificar el archivo privado.") from error
