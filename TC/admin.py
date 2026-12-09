from Webb.edicion import EntradaAdmin
from django import forms
from django.conf import settings
from django.contrib import admin
from django.core import signing
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import Http404, HttpResponse, HttpResponseRedirect
from django.template.response import TemplateResponse
from django.urls import path, reverse

from . import conversion
from .models import RespaldoFisicaTC
from django.utils.html import strip_tags

from FISICARM.forms import EditorTiptap
from .forms import FisicaTCForm, METADATOS, TEXTOS
from .models import tcabdomen,  tctorax, tcneuro,  tcotros,  fisicatc,  casotc,  novedadestc,  signostc 

# Register your models here.
#----------------------------------Categorias abdomen--------------------------------------------------# 
class tcabdomenAdmin(EntradaAdmin):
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
class tcneurorAdmin(EntradaAdmin):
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
class tcotrosAdmin(EntradaAdmin):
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
class tctoraxAdmin(EntradaAdmin):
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

    def get_urls(self):
        revisar = self.admin_site.admin_view(self.revisar_conversion)
        return [path("<int:pk>/revision/", revisar, name="tc_revisar_conversion"), *super().get_urls()]

    def render_change_form(self, request, context, add=False, change=False, form_url="", obj=None):
        respuesta = super().render_change_form(request, context, add, change, form_url, obj)
        if change and getattr(settings, "TC_TIPTAP_LOCAL", False) and self.has_change_permission(request, obj):
            respuesta.template_name = "admin/tc/fisicatc/edicion.html"
            context["version_tc"] = conversion.huella(conversion.campos(obj))
            if obj.editor_origen == "historico":
                context["accion_tc"] = "conversión a Tiptap"
            elif obj.editor_origen == "tiptap" and RespaldoFisicaTC.objects.filter(
                    entrada=obj, operacion="convertir").exists():
                context["accion_tc"] = "restauración del original"
        return respuesta

    def changeform_view(self, request, object_id=None, form_url="", extra_context=None):
        # Una pestaña anterior a la conversión no debe borrar el texto del otro editor.
        if object_id and request.method == "POST" and getattr(settings, "TC_TIPTAP_LOCAL", False):
            with transaction.atomic():
                obj = self.get_queryset(request).select_for_update().filter(pk=object_id).first()
                if not obj or not self.has_change_permission(request, obj):
                    raise PermissionDenied
                if request.POST.get("version_tc") != conversion.huella(conversion.campos(obj)):
                    return HttpResponse("La entrada ha cambiado. Vuelve a abrirla antes de guardar.", status=409)
                return super().changeform_view(request, object_id, form_url, extra_context)
        return super().changeform_view(request, object_id, form_url, extra_context)

    def revisar_conversion(self, request, pk):
        if not getattr(settings, "TC_TIPTAP_LOCAL", False):
            raise Http404
        volver = reverse("admin:TC_fisicatc_change", args=[pk])
        contexto = {**self.admin_site.each_context(request), "volver": volver}
        estado = 200
        with transaction.atomic():
            consulta = self.get_queryset(request)
            if request.method == "POST":
                consulta = consulta.select_for_update()
            obj = consulta.filter(pk=pk).first()
            if obj is None:
                raise Http404
            if not self.has_change_permission(request, obj):
                raise PermissionDenied
            contexto["title"] = f"Revisión de Física de TC · {obj.title}"
            try:
                plan = conversion.preparar(obj)
            except ValidationError as error:
                contexto["error"] = " ".join(error.messages)
                estado = 409
            else:
                firma = [request.user.pk, pk, plan["version"]]
                if request.method == "POST":
                    try:
                        recibida = signing.loads(request.POST.get("revision", ""), salt="tc.revision", max_age=1800)
                    except signing.BadSignature:
                        recibida = None
                    if recibida != firma or request.POST.get("confirmar") != "si":
                        contexto["error"] = "Falta confirmación o la revisión ha cambiado o caducado. Vuelve a comparar."
                        estado = 409
                    else:
                        try:
                            conversion.aplicar(obj, plan)
                        except ValidationError as error:
                            transaction.set_rollback(True)
                            contexto["error"] = " ".join(error.messages)
                            return TemplateResponse(request, "admin/tc/fisicatc/comparar.html", contexto, status=409)
                        self.log_change(request, obj, "Copia privada y operación de Física TC: " + plan["accion"])
                        self.message_user(request, "Copia guardada y ambos textos actualizados.")
                        return HttpResponseRedirect(volver)
                else:
                    contexto.update(accion=plan["accion"], restaurar=plan["accion"] == "restaurar",
                                    filas=plan["filas"], archivos=plan["actual"]["archivos"].values(),
                                    enlaces=plan["enlaces"], revision=signing.dumps(firma, salt="tc.revision"))
        return TemplateResponse(request, "admin/tc/fisicatc/comparar.html", contexto, status=estado)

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
class casotcAdmin(EntradaAdmin):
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
class signostcAdmin(EntradaAdmin):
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