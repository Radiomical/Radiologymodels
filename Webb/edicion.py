"""Política de edición compartida. La conversión voluntaria sigue limitada a Física TC."""
from ckeditor.fields import RichTextField
from django import forms
from django.conf import settings
from django.contrib import admin
from django.utils.html import format_html_join, strip_tags

from FISICARM.forms import EditorTiptap
from TC.forms import validar_texto_tc


# Ningún archivo, relación, fecha de publicación ni texto enriquecido entra en esta lista.
METADATOS = ("title", "subtitulo", "autor", "explicaautor", "bibliografia", "title2", "title3",
             "description", *[f"datosimagen{i}" for i in range(1, 7)])


class TextoVisual(forms.CharField):
    def clean(self, value):
        html = validar_texto_tc(super().clean(value) or "")
        if self.required and not strip_tags(html).replace("&nbsp;", " ").strip():
            raise forms.ValidationError("Escribe el contenido de este apartado.")
        return html


class EntradaForm(forms.ModelForm):
    def clean(self):
        datos = super().clean()
        for nombre in self.changed_data:
            # Algunas plantillas históricas aplican safe también a campos de texto plano.
            campo = self.fields[nombre]
            if isinstance(campo, forms.CharField) and not isinstance(campo, TextoVisual):
                if "<" in (datos.get(nombre) or ""):
                    self.add_error(nombre, "Usa texto sin etiquetas HTML.")
            if isinstance(campo, TextoVisual) and nombre in self.errors:
                campo.widget = forms.Textarea()
        for numero in ("2", "3"):
            titulo, texto = "title" + numero, "contenido" + numero
            if titulo in self.fields and (texto in self.fields or titulo in self.changed_data):
                if datos.get(texto, getattr(self.instance, texto, None)) and not datos.get(titulo):
                    self.add_error(titulo, "Añade un título para mostrar este apartado.")
        return datos


class EntradaAdmin(admin.ModelAdmin):
    """Mantener la configuración particular de cada listado, permisos y relaciones."""
    def activo(self):
        return self.model._meta.app_label in getattr(settings, "APPS_TIPTAP", ())

    def protegido(self, obj):
        return self.activo() and obj is not None and obj.editor_origen != "tiptap"

    def get_list_display(self, request):
        columnas = super().get_list_display(request)
        return (*columnas, "editor_origen") if self.activo() else columnas

    def metadatos(self):
        disponibles = {f.name for f in self.model._meta.fields if f.editable and
                       not isinstance(f, RichTextField) and f.get_internal_type() in ("CharField", "TextField")}
        return [k for k in METADATOS if k in disponibles]

    @admin.display(description="Textos originales (consulta sin formato)")
    def consulta_historica(self, obj):
        return format_html_join("", "<p><strong>{}</strong></p><p>{}</p>", (
            (f.verbose_name, strip_tags(getattr(obj, f.name) or ""))
            for f in self.model._meta.fields if isinstance(f, RichTextField)
        ))

    def get_readonly_fields(self, request, obj=None):
        campos = super().get_readonly_fields(request, obj)
        return (*campos, "consulta_historica") if self.protegido(obj) else campos

    def get_fieldsets(self, request, obj=None):
        if self.protegido(obj):
            return [("Contenido histórico protegido", {
                "description": "Solo se guardan los metadatos. Los textos, archivos y relaciones se conservan.",
                "fields": [*self.metadatos(), "consulta_historica"],
            })]
        return super().get_fieldsets(request, obj)

    def get_form(self, request, obj=None, **kwargs):
        if self.activo():
            kwargs["form"] = EntradaForm
        return super().get_form(request, obj, **kwargs)

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if self.activo() and isinstance(db_field, RichTextField):
            return TextoVisual(label=db_field.verbose_name, required=not db_field.blank,
                               widget=EditorTiptap(attrs={"data-tiptap": "tc", "rows": 10}))
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    def save_model(self, request, obj, form, change):
        if self.activo():
            if not change:
                obj.editor_origen = "tiptap"
            elif self.protegido(obj):
                cambios = [k for k in self.metadatos() if k in form.changed_data]
                if cambios:
                    if hasattr(obj, "updated"):
                        cambios.append("updated")
                    obj.save(update_fields=cambios)
                return
        super().save_model(request, obj, form, change)
