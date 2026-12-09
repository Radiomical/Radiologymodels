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


def validar_fragmento(fragmento, *, validar_estilo=None):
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
    # La serialización de ElementTree es recursiva. Limitar la profundidad
    # antes de reconstruir HTML, incluso al leer contenido antiguo.
    pendientes = [(raiz, 0)]
    while pendientes:
        nodo, nivel = pendientes.pop()
        if nivel > 64:
            raise ValidationError("El contenido tiene demasiados niveles de anidamiento.")
        pendientes.extend((hijo, nivel + 1) for hijo in nodo)
        if nodo is raiz:
            continue
        # El perfil opcional de artículos valida su CSS por separado. RM sigue sin admitirlo.
        if validar_estilo and nodo.tag in ("span", "p") and set(nodo.attrib) == {"style"}:
            nodo.attrib["style"] = validar_estilo(nodo.tag, nodo.attrib["style"])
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


def validar_ecuacion(parrafo):
    """Comprueba la estructura MathML, sin interpretar el significado físico."""
    if len(parrafo) != 1 or parrafo[0].tag != "math":
        raise ValidationError("Incluye una sola expresión MathML dentro del párrafo.")
    if not "".join(parrafo[0].itertext()).strip():
        raise ValidationError("Introduce una fórmula con contenido.")
    argumentos = {"mfrac": 2, "msub": 2, "msup": 2, "msubsup": 3, "mover": 2, "munder": 2}
    for nodo in parrafo[0].iter():
        if nodo.tag in ("mi", "mn", "mo"):
            # Office conserva espacios duros y grupos vacíos en algunos índices.
            if len(nodo) or not nodo.text:
                raise ValidationError("Completa cada símbolo, número u operador.")
            continue
        if nodo is not parrafo[0] and nodo.tag not in argumentos and nodo.tag not in ("msqrt", "mrow"):
            raise ValidationError("Dentro de la fórmula solo se admiten elementos matemáticos.")
        if ((not len(nodo) and nodo.tag != "mrow") or len(nodo) != argumentos.get(nodo.tag, len(nodo))
                or (nodo.text or "").strip() or any((h.tail or "").strip() for h in nodo)):
            raise ValidationError("Revisa los componentes de la fórmula y sus índices.")


def validar_tabla(tabla):
    """Las filas pueden estar directamente en la tabla o agrupadas por CKEditor."""
    filas = tabla.findall(".//tr")
    if not filas or tabla.find(".//table") is not None:
        raise ValidationError("Usa una sola tabla con al menos una fila.")
    estructura = {"table": {"thead", "tbody", "tr"}, "thead": {"tr"},
                  "tbody": {"tr"}, "tr": {"td", "th"}}
    for nodo in tabla.iter():
        if nodo.tag in estructura and (
            not len(nodo) or (nodo.text or "").strip()
            or any(h.tag not in estructura[nodo.tag] or (h.tail or "").strip() for h in nodo)
        ):
            raise ValidationError("Revisa las filas y las celdas de la tabla.")


def formato_seguro(fragmento):
    """Escapa también los datos antiguos que incumplan las reglas actuales."""
    try:
        raiz = validar_fragmento(fragmento)
    except ValidationError:
        return escape(fragmento)
    # El Word puede enlazar por separado el espacio antes de una referencia.
    # Mantener el espacio y el enlace con texto, sin duplicar la parada de teclado.
    enlaces = list(raiz.iter("a"))
    rotulados = {a.get("href") for a in enlaces if "".join(a.itertext()).strip()}
    for enlace in enlaces:
        if not "".join(enlace.itertext()).strip():
            destino = enlace.get("href")
            if destino and destino not in rotulados:
                # Si es la única referencia, su URL validada conserva el acceso.
                enlace.text = destino
            else:
                enlace.tag = "span"
                enlace.attrib.clear()
    # Solo se marca como seguro el HTML reconstruido, nunca la entrada original.
    html = ET.tostring(raiz, encoding="unicode", method="html")
    return mark_safe(html.removeprefix("<div>").removesuffix("</div>"))
