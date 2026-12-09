"""Edición de un único bloque, sin cargar un editor por cada párrafo del capítulo."""

import re
from uuid import uuid4

from ckeditor.widgets import CKEditorWidget
from django import forms
from django.conf import settings
from django.core.validators import MaxValueValidator

from .lectura import formato_seguro, validar_ecuacion, validar_fragmento, validar_tabla
from .models import BloqueContenido, Capitulo, Experimento
from .modulos import MODULOS, resolver


Tipo = BloqueContenido.Tipo
FORMULA = re.compile(r"<math\b[^>]*>.*?</math>", re.S)
MARCADOR = re.compile(r"\[\[F([0-9]+)\]\]")


def editor(tipo):
    """La configuración pertenece a este widget y no altera los artículos de RM."""
    if not getattr(settings, "FISICARM_CKEDITOR_LOCAL", False):
        return forms.Textarea(attrs={"rows": 12})
    widget = CKEditorWidget()
    barra = [["Bold", "Italic", "Underline", "Subscript", "Superscript"],
             ["Link", "Unlink"], ["Undo", "Redo"]]
    if tipo == Tipo.EPIGRAFE:
        barra.insert(0, ["Format"])
    else:
        barra.insert(1, ["NumberedList", "BulletedList"])
    if tipo == Tipo.TABLA:
        barra.append(["Table"])
    widget.config.update({
        "toolbar": barra, "width": "100%", "height": 170 if tipo == Tipo.EPIGRAFE else 310,
        "format_tags": "h2;h3;h4", "entities": False, "forcePasteAsPlainText": True,
        "allowedContent": "p br strong em u sub sup ul ol li h2 h3 h4 table tbody thead tr th td; a[!href]",
        "removePlugins": "elementspath,forms,flash,iframe,image,showblocks",
        "resize_enabled": False,
    })
    return widget


class BloqueForm(forms.Form):
    version = forms.CharField(widget=forms.HiddenInput)
    posicion = forms.IntegerField(label="Posición en el capítulo", min_value=1)

    def __init__(self, *args, bloque, posicion, total, eliminar=False, **kwargs):
        super().__init__(*args, **kwargs)
        self.bloque = bloque
        self.formulas = {}
        self.initial["version"] = bloque.capitulo.actualizado.isoformat()
        if eliminar:
            del self.fields["posicion"]
            self.fields["confirmar"] = forms.BooleanField(label="Confirmo que quiero eliminar este bloque")
            return

        campo = self.fields["posicion"]
        campo.widget = forms.Select(choices=[(i, i) for i in range(1, total + 1)])
        campo.validators.append(MaxValueValidator(total))
        self.initial["posicion"] = posicion
        if bloque.tipo == Tipo.EXPERIMENTO:
            opciones = Experimento.objects.filter(modulo__in=[k for k in MODULOS if resolver(k)])
            if bloque.capitulo.estado == Capitulo.Estado.PUBLICADO:
                opciones = opciones.filter(publicado=True)
            ids = list(opciones.values_list("pk", flat=True)[:2])
            self.fields["experimento"] = forms.ModelChoiceField(
                queryset=opciones, label="Experimento",
                initial=bloque.experimento_id or (ids[0] if len(ids) == 1 else None),
                help_text=("Elige un simulador. Los borradores solo se muestran en la vista previa."
                           if ids else "No hay simuladores disponibles. Revisa Experimentos en Admin."),
            )
            self.fields["experimento"].label_from_instance = lambda e: (
                e.nombre if e.publicado else f"{e.nombre} (borrador)"
            )
            return
        if bloque.tipo in (Tipo.IMAGEN, Tipo.TABLA, Tipo.ECUACION):
            etiquetas = {Tipo.IMAGEN: "Pie de figura", Tipo.TABLA: "Título de la tabla",
                         Tipo.ECUACION: "Descripción de la ecuación"}
            self.fields["leyenda"] = forms.CharField(
                label=etiquetas[bloque.tipo], initial=bloque.leyenda, required=False,
                max_length=500, widget=forms.Textarea(attrs={"rows": 2}),
            )
        if bloque.tipo == Tipo.IMAGEN:
            # FileInput evita que Django intente generar una URL pública del original.
            self.fields["imagen"] = forms.ImageField(
                label="Imagen PNG o JPEG", required=not bloque.imagen,
                widget=forms.FileInput(attrs={"accept": "image/png,image/jpeg"}),
                help_text="Deja este campo vacío para mantener la imagen actual." if bloque.imagen else "",
            )
            self.fields["texto_alternativo"] = forms.CharField(
                label="Texto alternativo", max_length=500, required=False, initial=bloque.texto_alternativo,
                help_text="Describe lo esencial de la imagen para quien no pueda verla.",
            )
            return

        original = bloque.contenido
        if original == "<p><hr/></p>":
            # CKEditor transforma un separador aislado en párrafos vacíos.
            return
        # La bibliografía del Word llegó como texto. Cambiamos solo la categoría
        # elegida por el autor, sin deducir referencias a partir de sus enlaces.
        if bloque.pk and bloque.tipo in (Tipo.TEXTO, Tipo.BIBLIOGRAFIA):
            self.fields["bibliografia"] = forms.BooleanField(
                label="Mostrar como bibliografía", required=False,
                initial=bloque.tipo == Tipo.BIBLIOGRAFIA,
            )
        ayuda = ""
        if bloque.tipo == Tipo.ECUACION:
            widget = forms.Textarea(attrs={"rows": 9})
            ayuda = "Edita el MathML dentro de un párrafo. Ejemplo: <p><math><mi>x</mi></math></p>"
        else:
            if bloque.tipo == Tipo.EPIGRAFE:
                original = original or "<h2></h2>"
                ayuda = "Usa el menú de formato para elegir el nivel del epígrafe."
            elif bloque.tipo == Tipo.TABLA:
                ayuda = "Crea una tabla por bloque. Pulsa dentro de una celda para modificar filas y columnas."
            elif bloque.tipo == Tipo.BIBLIOGRAFIA:
                ayuda = "Añade una referencia por párrafo o usa una lista numerada. Enlaza el DOI o la fuente con https://."

            # Word incluye MathML que CKEditor 4 descartaría al abrir el bloque.
            # Guardamos las fórmulas en el servidor y solo enviamos sus referencias.
            def sustituir(coincidencia):
                clave = f"[[F{len(self.formulas) + 1}]]"
                self.formulas[clave] = coincidencia.group()
                return clave

            original = FORMULA.sub(sustituir, original)
            widget = editor(bloque.tipo)
            try:
                validar_fragmento(original)
            except forms.ValidationError:
                widget = forms.Textarea()
        self.fields["contenido"] = forms.CharField(
            label=bloque.get_tipo_display(), widget=widget, initial=original, help_text=ayuda,
        )

    def clean_imagen(self):
        imagen = self.cleaned_data["imagen"]
        if imagen:
            extension = {"PNG": "png", "JPEG": "jpg"}.get(imagen.image.format)
            if not extension:
                raise forms.ValidationError("Selecciona una imagen en formato PNG o JPEG.")
            # Una sustitución nunca escribe encima del archivo importado.
            imagen.name = f"{uuid4()}.{extension}"
        return imagen

    def clean_contenido(self):
        valor = self.cleaned_data["contenido"]
        tipo = self.bloque.tipo
        if tipo == Tipo.TABLA:
            # Al insertar una tabla, CKEditor deja un párrafo para situar el
            # cursor fuera de ella. Solo se descarta si está realmente vacío.
            valor = re.sub(r"(</table>)\s*<p>(?:\s|&nbsp;|<br\s*/?>)*</p>$", r"\1", valor)
        raiz = validar_fragmento(valor)
        if tipo != Tipo.ECUACION:
            # Comprobamos los marcadores en nodos de texto, nunca en atributos.
            referencias = [m.group() for texto in raiz.itertext() for m in MARCADOR.finditer(texto)]
            literales = [m.group() for m in MARCADOR.finditer(valor)]
            if (sorted(referencias) != sorted(self.formulas) or referencias != literales
                    or raiz.find(".//math") is not None):
                raise forms.ValidationError("Conserva cada marcador de fórmula exactamente una vez.")
            valor = MARCADOR.sub(lambda m: self.formulas[m.group()], valor)
            raiz = validar_fragmento(valor)

        permitidos = {
            Tipo.TEXTO: {"p", "ol", "ul"}, Tipo.EPIGRAFE: {"h2", "h3", "h4"},
            Tipo.TABLA: {"table"}, Tipo.ECUACION: {"p"},
            Tipo.BIBLIOGRAFIA: {"p", "ol", "ul"},
        }
        if (not "".join(raiz.itertext()).strip() or (raiz.text or "").strip()
                or any(n.tag not in permitidos[tipo] or (n.tail or "").strip() for n in raiz)
                or (tipo not in (Tipo.TEXTO, Tipo.BIBLIOGRAFIA) and len(raiz) != 1)):
            raise forms.ValidationError("Revisa el contenido y el formato de este tipo de bloque.")
        if tipo == Tipo.ECUACION:
            validar_ecuacion(raiz[0])
        if tipo == Tipo.TABLA:
            validar_tabla(raiz[0])
        return valor

    @property
    def referencias(self):
        return [(clave, formato_seguro(xml)) for clave, xml in self.formulas.items()]

    def clean(self):
        datos = super().clean()
        if "contenido" in self.errors:
            # No reintroducir HTML rechazado en el iframe del editor.
            self.fields["contenido"].widget = forms.Textarea()
        return datos
