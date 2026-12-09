from django import forms
from django.conf import settings
from django.contrib import admin
from django.utils.html import strip_tags

from FISICARM.forms import EditorTiptap
from .forms import FisicaTCForm, METADATOS, TEXTOS
from .models import tcabdomen,  tctorax, tcneuro,  tcotros,  fisicatc,  casotc,  novedadestc,  signostc 

# Register your models here.
#----------------------------------Categorias abdomen--------------------------------------------------# 
class tcabdomenAdmin(admin.ModelAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .
    #para cambiar el nombre de post categories y que te aparezca en el panel de administrador es la ultima linea de la def .

 
        #----------------------------------Categorias patologia neuro--------------------------------------------------#
class tcneurorAdmin(admin.ModelAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'utilidades')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .
    #para cambiar el nombre de post categories y que te aparezca en el panel de administrador es la ultima linea de la def .

 
 #----------------------------------Categorias patologia otros--------------------------------------------------#     
class tcotrosAdmin(admin.ModelAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'contenido')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .
    #para cambiar el nombre de post categories y que te aparezca en el panel de administrador es la ultima linea de la def .

 
#----------------------------------Categorias patologia torax--------------------------------------------------# 
class tctoraxAdmin(admin.ModelAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'contenido')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .
    #para cambiar el nombre de post categories y que te aparezca en el panel de administrador es la ultima linea de la def .

 
#----------------------------------fisica--------------------------------------------------#

class fisicatcAdmin(admin.ModelAdmin):
    readonly_fields = ("created", "updated")
    list_display = ("title", "published", "editor_origen")
    ordering = ("published", "created")
    search_fields = ("title", "contenido2", "contenido3")
    date_hierarchy = "published"
    list_filter = ("title", "published")

    def protegido(self, obj):
        # Ante una procedencia desconocida nunca abrir el texto en un editor.
        return obj is not None and obj.editor_origen != "tiptap"

    def get_fields(self, request, obj=None):
        if not getattr(settings, "TC_TIPTAP_LOCAL", False):
            return super().get_fields(request, obj)
        if self.protegido(obj):
            return (*METADATOS, "consulta2", "consulta3", *self.readonly_fields)
        return ("title", "subtitulo", "published", "imagen1", "datosimagen1",
                "imagen2", "datosimagen2", "imagen3", "datosimagen3", "imagen4",
                "datosimagen4", "video", "autor", "explicaautor", "title2",
                "contenido2", "title3", "contenido3", "bibliografia", *self.readonly_fields)

    def get_readonly_fields(self, request, obj=None):
        if getattr(settings, "TC_TIPTAP_LOCAL", False) and self.protegido(obj):
            return (*self.readonly_fields, "consulta2", "consulta3")
        return self.readonly_fields

    def get_fieldsets(self, request, obj=None):
        if getattr(settings, "TC_TIPTAP_LOCAL", False) and self.protegido(obj):
            return [("Contenido histórico protegido", {
                "description": "Puedes editar los metadatos. Los textos se muestran sin formato. "
                               "El HTML original y los archivos se conservan.",
                "fields": self.get_fields(request, obj),
            })]
        return super().get_fieldsets(request, obj)

    @admin.display(description="Contenido 2 (consulta)")
    def consulta2(self, obj):
        return strip_tags(obj.contenido2 or "")

    @admin.display(description="Contenido 3 (consulta)")
    def consulta3(self, obj):
        return strip_tags(obj.contenido3 or "")

    def get_form(self, request, obj=None, **kwargs):
        if getattr(settings, "TC_TIPTAP_LOCAL", False):
            kwargs["form"] = FisicaTCForm
        return super().get_form(request, obj, **kwargs)

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if getattr(settings, "TC_TIPTAP_LOCAL", False) and db_field.name in TEXTOS:
            # RichTextField fuerza CKEditor incluso si se le pasa otro widget.
            return forms.CharField(label=db_field.verbose_name, required=False, strip=False,
                                   widget=EditorTiptap(attrs={"data-tiptap": "tc", "rows": 12}))
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    def save_model(self, request, obj, form, change):
        if getattr(settings, "TC_TIPTAP_LOCAL", False):
            if not change:
                obj.editor_origen = "tiptap"
            elif self.protegido(obj):
                # Tampoco sobrescribir archivos o HTML cambiados desde otra sesión.
                cambios = [k for k in METADATOS if k in form.changed_data]
                if cambios:
                    obj.save(update_fields=[*cambios, "updated"])
                return
        super().save_model(request, obj, form, change)

 
#----------------------------------casos--------------------------------------------------#
class casotcAdmin(admin.ModelAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

 
#----------------------------------novedadeds--------------------------------------------------#
class novedadestcAdmin(admin.ModelAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

 

#----------------------------------signos--------------------------------------------------#
class signostcAdmin(admin.ModelAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

 


#----------------------------------patologia abdomen--------------------------------------------------#
admin.site.register(tcabdomen,tcabdomenAdmin)
 
#----------------------------------patologia ptorax--------------------------------------------------#
admin.site.register(tctorax,tctoraxAdmin)
 
#----------------------------------patologia neuro-------------------------------------------------#
admin.site.register(tcneuro,tcneurorAdmin)
 
#----------------------------------patologia otros-------------------------------------------------#
admin.site.register(tcotros, tcotrosAdmin)
 
#----------------------------------fisica--------------------------------------------------#
admin.site.register(fisicatc,fisicatcAdmin)
 
#----------------------------------casos--------------------------------------------------#
admin.site.register(casotc,casotcAdmin)
 
#----------------------------------novedadeds--------------------------------------------------#
admin.site.register(signostc,signostcAdmin)
 
#----------------------------------signos--------------------------------------------------#