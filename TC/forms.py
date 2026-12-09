"""Edición local de Física de TC. El origen se determina siempre en el servidor."""
from xml.etree import ElementTree as ET

from django import forms

from FISICARM.lectura import validar_fragmento
from .models import fisicatc


METADATOS = (
    "title", "subtitulo", "autor", "explicaautor", "title2", "title3",
    "datosimagen1", "datosimagen2", "datosimagen3", "datosimagen4", "bibliografia",
)
TEXTOS = ("contenido2", "contenido3")


def validar_texto_tc(html):
    """Reconstruir solo el HTML de TC que la plantilla pública mostrará con safe."""
    raiz = validar_fragmento(html)
    permitidas = set("p h4 strong em u br a sub sup ul ol li table tbody tr th td".split())
    for nodo in raiz.iter():
        if nodo is raiz:
            continue
        if nodo.tag not in permitidas or set(nodo.attrib) - ({"href"} if nodo.tag == "a" else set()):
            raise forms.ValidationError("Usa los formatos de la barra y los campos separados de imagen.")
    # La validación común comprueba los enlaces HTTP(S). Serializar elimina
    # declaraciones de espacios de nombres y escapa los caracteres especiales.
    html = ET.tostring(raiz, encoding="unicode", method="html")
    return html.removeprefix("<div>").removesuffix("</div>")


class FisicaTCForm(forms.ModelForm):
    class Meta:
        model = fisicatc
        fields = METADATOS

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Sin una imagen no hace falta inventar un pie para poder guardar.
        for numero in range(1, 5):
            nombre = f"datosimagen{numero}"
            if nombre in self.fields:
                self.fields[nombre].required = False
        if self.instance._state.adding:
            # Evitar que los ejemplos históricos del modelo se publiquen por defecto.
            for nombre in (*TEXTOS, "subtitulo", "autor", "explicaautor", "bibliografia",
                           "datosimagen1", "datosimagen2", "datosimagen3", "datosimagen4"):
                self.initial.setdefault(nombre, "")
                if nombre in self.fields:
                    self.fields[nombre].initial = ""

    def clean(self):
        datos = super().clean()
        # La plantilla histórica muestra los títulos con el filtro safe.
        # Conservar títulos antiguos intactos, pero impedir introducir HTML nuevo.
        for nombre in ("title", "title2", "title3"):
            if nombre in self.changed_data and "<" in (datos.get(nombre) or ""):
                self.add_error(nombre, "Escribe el título como texto sin etiquetas HTML.")
        for numero in range(1, 5):
            pie, imagen = f"datosimagen{numero}", f"imagen{numero}"
            if pie in datos and not datos[pie] and datos.get(imagen):
                self.add_error(pie, "Añade una descripción a esta imagen.")
        for numero in ("2", "3"):
            titulo, texto = "title" + numero, "contenido" + numero
            if texto in datos:
                try:
                    datos[texto] = validar_texto_tc(datos[texto] or "")
                except forms.ValidationError as error:
                    # Tras un POST inválido no interpretar el HTML rechazado en el navegador.
                    self.fields[texto].widget = forms.Textarea()
                    self.add_error(texto, error)
            contenido = datos.get(texto) if texto in self.fields else getattr(self.instance, texto)
            if contenido and not datos.get(titulo) and (texto in self.fields or titulo in self.changed_data):
                self.add_error(titulo, "La página solo muestra este contenido cuando tiene título.")
        return datos
