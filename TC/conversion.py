"""Conversión por entrada. El navegador nunca proporciona el HTML que se guardará."""
import base64
import hashlib
import json
import re
from copy import deepcopy

from bs4 import BeautifulSoup, NavigableString
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.safestring import mark_safe

from FISICARM.lectura import validar_url
from .forms import TEXTOS, validar_texto_tc
from .models import RespaldoFisicaTC


# Solo se previsualizan formatos conocidos. No se permiten URL de CSS ni contenido activo.
ESTILO = re.compile(r"color:#[0-9a-f]{6}|font-size:[1-9][0-9]?(?:pt|px)|font-family:Arial|margin-left:40px", re.I)
MAX_ARCHIVOS = 16 * 1024 * 1024


def huella(datos):
    serie = json.dumps(datos, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(serie.encode()).hexdigest()


def campos(obj):
    """Conservar nulos, fechas completas, rutas y los textos exactos, incluidos CRLF."""
    valores = {}
    for campo in obj._meta.concrete_fields:
        valor = campo.value_from_object(obj)
        if isinstance(campo, models.DateTimeField):
            valor = valor.isoformat()
        elif isinstance(campo, models.FileField):
            valor = str(valor)
        valores[campo.name] = valor
    return valores


def instantanea(obj):
    """Los archivos pequeños se incluyen en la misma transacción, fuera de Media pública."""
    valores = campos(obj)
    archivos = {}
    disponible = MAX_ARCHIVOS
    for nombre in ("imagen1", "imagen2", "imagen3", "imagen4", "video"):
        recurso = getattr(obj, nombre)
        if not recurso:
            continue
        try:
            with recurso.storage.open(recurso.name, "rb") as fichero:
                contenido = fichero.read(disponible + 1)
        except (OSError, ValueError) as error:
            raise ValidationError("No se pudo leer un archivo asociado. Revisa los recursos.") from error
        disponible -= len(contenido)
        if disponible < 0:
            raise ValidationError("Los archivos superan 16 MiB. Se necesita un respaldo específico.")
        archivos[nombre] = {"ruta": recurso.name, "bytes": len(contenido),
                            "sha256": hashlib.sha256(contenido).hexdigest(),
                            "base64": base64.b64encode(contenido).decode("ascii")}
    return {"campos": valores, "huellas": {k: huella(v) for k, v in valores.items()}, "archivos": archivos}


def adaptar(html):
    """Crear una vista segura del original y una propuesta que admite el editor de TC."""
    if not html:
        return "", html, []
    original = BeautifulSoup(html, "html.parser")
    cambios = set()
    for nodo in original.descendants:
        if isinstance(nodo, NavigableString):
            if type(nodo) is not NavigableString:
                raise ValidationError("El texto contiene instrucciones o comentarios no compatibles.")
            continue
        if nodo.name not in "p h3 h4 span strong em u sub sup a ul ol li br table tbody tr th td".split():
            raise ValidationError("Hay elementos no compatibles. Se mantiene la entrada protegida.")
        for clave, valor in nodo.attrs.items():
            if clave == "href" and nodo.name == "a":
                validar_url(valor)
            elif clave == "style" and nodo.name in ("p", "span"):
                if valor == "display:none" and not nodo.get_text(strip=True) and not nodo.find(True):
                    cambios.add("Se omite un espacio oculto vacío.")
                elif ESTILO.fullmatch(valor):
                    cambios.add("Se retira el estilo " + valor + ".")
                else:
                    raise ValidationError("Hay estilos sin revisar. No se puede convertir esta entrada.")
            else:
                raise ValidationError("El contenido tiene atributos no compatibles.")
    # Solo se marca como seguro el árbol reconstruido con etiquetas y atributos validados.
    vista = mark_safe(original.decode())
    propuesta = deepcopy(original)
    for nodo in propuesta.find_all(True):
        if nodo.get("style") == "display:none":
            nodo.decompose()
            continue
        nodo.attrs.pop("style", None)
        if nodo.name == "span":
            nodo.unwrap()
        elif nodo.name == "h3":
            nodo.name = "h4"
            cambios.add("Los encabezados H3 pasan a H4 bajo el título de la sección.")
    # Los saltos de maquetación entre bloques no deben crear párrafos adicionales.
    for nodo in list(propuesta.find_all(string=True)):
        if nodo.parent.name in ("[document]", "ul", "ol") and not nodo.strip():
            nodo.extract()
    salida = validar_texto_tc(propuesta.decode())
    return vista, salida, sorted(cambios)


def preparar(obj):
    """Recalcular las dos versiones en cada petición y vincularlas a una sola revisión."""
    actual = instantanea(obj)
    restaurar = obj.editor_origen == "tiptap"
    if restaurar:
        copia = RespaldoFisicaTC.objects.filter(entrada=obj, operacion="convertir").order_by("-pk").first()
        if not copia or copia.huella != huella(copia.datos) or copia.datos["campos"]["id"] != obj.pk:
            raise ValidationError("No se encontró una copia íntegra de esta entrada.")
        if copia.datos["archivos"] != actual["archivos"]:
            raise ValidationError("Han cambiado los archivos. Revisa el respaldo antes de restaurar.")
        fuente = copia.datos["campos"]
    elif obj.editor_origen == "historico":
        fuente = actual["campos"]
    else:
        raise ValidationError("No se conoce el origen de esta entrada.")
    filas, textos = [], {}
    for nombre in TEXTOS:
        titulo = getattr(obj, "title" + nombre[-1])
        if fuente[nombre] and not titulo:
            raise ValidationError("Añade el título de cada sección con contenido antes de continuar.")
        vista, propuesta, cambios = adaptar(fuente[nombre])
        if restaurar:
            # La restauración recupera los bytes originales, nunca la previsualización normalizada.
            izquierda, derecha = adaptar(getattr(obj, nombre))[0], vista
            textos[nombre] = fuente[nombre]
        else:
            izquierda, derecha = vista, mark_safe(propuesta or "")
            textos[nombre] = propuesta
        filas.append((titulo or "Sección " + nombre[-1], izquierda, derecha, cambios))
    accion = "restaurar" if restaurar else "convertir"
    enlaces = []
    for lado in (1, 2):
        urls = [a["href"] for fila in filas
                for a in BeautifulSoup(fila[lado], "html.parser").select("a[href]")]
        enlaces.append(urls)
    if not restaurar and enlaces[0] != enlaces[1]:
        raise ValidationError("Los enlaces no coinciden. No se realizará la conversión.")
    return {"accion": accion, "actual": actual, "filas": filas, "textos": textos, "enlaces": enlaces,
            "version": huella([accion, actual, textos])}


def aplicar(obj, plan):
    """La vista mantiene el bloqueo y la transacción hasta registrar también la operación."""
    datos = plan["actual"]
    RespaldoFisicaTC.objects.create(entrada=obj, operacion=plan["accion"], datos=datos, huella=huella(datos))
    for nombre, texto in plan["textos"].items():
        setattr(obj, nombre, texto)
    obj.editor_origen = "historico" if plan["accion"] == "restaurar" else "tiptap"
    obj.save(update_fields=[*TEXTOS, "editor_origen", "updated"])
