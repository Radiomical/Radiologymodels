"""Reglas compartidas por el formulario y la lectura privada de los bloques."""

import re
from xml.etree import ElementTree as ET

from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.utils.html import escape
from django.utils.safestring import mark_safe


ETIQUETAS = frozenset(
    "p h2 h3 h4 strong em u br hr a sub sup ul ol li table thead tbody tr th td "
    "math mfrac msubsup mover msqrt munder mn mrow mo msub mi msup".split()
)
validar_url = URLValidator(schemes=["https", "http"])


def validar_fragmento(fragmento):
    """Admite varios párrafos de CKEditor y el MathML procedente del Word."""
    # El contenedor permite varios nodos hermanos. No aceptamos declaraciones XML,
    # entidades externas ni instrucciones de procesamiento del texto recibido.
    if "<!" in fragmento or "<?" in fragmento:
        raise ValidationError("El contenido incluye una declaración no permitida.")
    xml = re.sub(r"<(br|hr)\s*>", r"<\1/>", fragmento.replace("&nbsp;", "&#160;"))
    try:
        raiz = ET.fromstring(f"<div>{xml}</div>")
    except ET.ParseError as error:
        raise ValidationError("Revisa las etiquetas y los caracteres especiales.") from error
    for nodo in raiz.iter():
        if nodo is raiz:
            continue
        if nodo.tag not in ETIQUETAS:
            raise ValidationError("Hay etiquetas que no se admiten en este bloque.")
        if nodo.tag in ("hr", "br") and (len(nodo) or nodo.text):
            raise ValidationError("Los saltos y separadores deben estar vacíos.")
        for atributo, valor in nodo.attrib.items():
            if nodo.tag == "a" and atributo == "href":
                validar_url(valor)
            elif atributo not in {"accent", "stretchy"} or valor not in {"true", "false"}:
                raise ValidationError("Hay atributos no permitidos. Pega el texto sin formato.")
    return raiz


def formato_seguro(fragmento):
    """Escapa también los datos antiguos que incumplan las reglas actuales."""
    try:
        raiz = validar_fragmento(fragmento)
    except ValidationError:
        return escape(fragmento)
    # Solo se marca como seguro el HTML reconstruido, nunca la entrada original.
    html = ET.tostring(raiz, encoding="unicode", method="html")
    return mark_safe(html.removeprefix("<div>").removesuffix("</div>"))
