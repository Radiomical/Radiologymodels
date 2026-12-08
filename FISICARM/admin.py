"""Edición de capítulos en el administrador con OTP ya configurado en Webb."""

from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.html import format_html
from django.utils import timezone

from . import views
from .edicion import guardar_bloque
from .forms import BloqueForm
from .lectura import formato_seguro
from .models import BloqueContenido, Capitulo, Experimento
from .modulos import resolver


@admin.register(Experimento)
class ExperimentoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "publicado", "instalado", "enlace")
    list_filter = ("publicado",)
    prepopulated_fields = {"slug": ("nombre",)}
    search_fields = ("nombre",)

    @admin.display(boolean=True, description="Módulo instalado")
    def instalado(self, obj):
        return resolver(obj.modulo) is not None

    @admin.display(description="Laboratorio")
    def enlace(self, obj):
        if obj.disponible:
            return format_html('<a href="{}">Abrir experimento</a>', reverse("fisicarm:experimento", args=[obj.slug]))
        return "Sin publicar" if self.instalado(obj) else "Revisar módulo"


@admin.register(Capitulo)
class CapituloAdmin(admin.ModelAdmin):
    """Permite reorganizar varios capítulos sin abrir cada ficha."""

    change_list_template = "fisicarm/lista_admin.html"
    list_display = ("titulo", "orden", "situacion", "fecha_publicacion", "autor", "lectura")
    list_editable = ("orden",)
    list_filter = ("estado", "fecha_publicacion")
    search_fields = ("titulo", "subtitulo", "resumen", "autor", "slug")
    prepopulated_fields = {"slug": ("titulo",)}
    readonly_fields = ("uuid", "creado", "actualizado", "lectura")
    fieldsets = (
        ("Capítulo", {"fields": ("titulo", "slug", "subtitulo", "resumen", "lectura")}),
        ("Publicación", {"fields": ("orden", "estado", "fecha_publicacion")}),
        ("Créditos", {"fields": ("autor", "fuente_editorial")}),
        ("Registro", {"classes": ("collapse",), "fields": ("uuid", "creado", "actualizado")}),
    )

    def get_urls(self):
        # admin_view exige la misma sesión OTP para la página y para cada imagen.
        proteger = self.admin_site.admin_view
        return [
            path("vista-previa/", proteger(self.previa), name="fisicarm_biblioteca"),
            path("<int:pk>/vista-previa/", proteger(self.previa), name="fisicarm_previa"),
            path("<int:pk>/nuevo/<str:tipo>/", proteger(self.editar), name="fisicarm_nuevo"),
            path("<int:pk>/editar/<uuid:uid>/", proteger(self.editar), name="fisicarm_editar"),
            path("<int:pk>/eliminar/<uuid:uid>/", proteger(self.editar),
                 {"eliminar": True}, name="fisicarm_eliminar"),
            path("<int:pk>/leer/", proteger(self.leer), name="fisicarm_leer"),
            path("figura/<uuid:uid>/", proteger(self.figura), name="fisicarm_figura"),
        ] + super().get_urls()

    @admin.display(description="Contenido")
    def lectura(self, capitulo):
        if not capitulo or not capitulo.pk:
            return "Guarda la ficha para consultar sus bloques."
        url = reverse("admin:fisicarm_leer", args=[capitulo.pk])
        previa = reverse("admin:fisicarm_previa", args=[capitulo.pk])
        return format_html('<a href="{}">Leer capítulo</a> · <a href="{}">Vista previa</a>', url, previa)

    def previa(self, request, pk=None):
        # Solo estas rutas pasan por admin_view (sesión OTP). Un parámetro de
        # la URL pública nunca puede activar el acceso a borradores.
        if not self.has_view_permission(request):
            raise PermissionDenied
        capitulos = [c for c in self.get_queryset(request) if self.has_view_permission(request, c)]
        for capitulo in capitulos:
            capitulo.situacion = self.situacion(capitulo)
        if pk is None:
            return views.biblioteca(request, capitulos, previa=True)
        actual = next((c for c in capitulos if c.pk == pk), None)
        if actual is None:
            raise Http404
        return views.lector(request, capitulos, actual.slug, previa=True)

    def leer(self, request, pk):
        capitulo = get_object_or_404(Capitulo, pk=pk)
        if not self.has_view_permission(request, capitulo):
            raise PermissionDenied
        bloques = views.preparar_bloques(capitulo)
        permisos = self.permisos_bloques(request, capitulo)
        return TemplateResponse(request, "fisicarm/lectura.html", {
            **self.admin_site.each_context(request), "title": capitulo.titulo,
            "capitulo": capitulo, "bloques": bloques,
            "permisos": permisos, "tipos": BloqueContenido.Tipo.choices,
            "editando": bool(permisos) and request.GET.get("editar") == "1",
        })

    def permisos_bloques(self, request, capitulo):
        if not self.has_change_permission(request, capitulo):
            return set()
        return {accion for accion in ("add", "change", "delete")
                if request.user.has_perm(f"FISICARM.{accion}_bloquecontenido")}

    def editar(self, request, pk, uid=None, tipo=None, eliminar=False):
        capitulo = get_object_or_404(Capitulo, pk=pk)
        accion = "delete" if eliminar else "change" if uid else "add"
        if accion not in self.permisos_bloques(request, capitulo):
            raise PermissionDenied
        total = capitulo.bloques.count()
        if uid:
            # El UUID debe pertenecer al capítulo al que apunta la URL.
            bloque = get_object_or_404(capitulo.bloques, uuid=uid)
            posicion = capitulo.bloques.filter(orden__lt=bloque.orden).count() + 1
        else:
            if tipo not in BloqueContenido.Tipo.values:
                raise Http404
            bloque = BloqueContenido(capitulo=capitulo, tipo=tipo)
            total += 1
            posicion = request.GET.get("posicion", total)

        volver = reverse("admin:fisicarm_leer", args=[pk]) + "?editar=1"
        enviado = request.method == "POST"
        form = BloqueForm(request.POST if enviado else None, request.FILES if enviado else None,
                          bloque=bloque, posicion=posicion, total=total, eliminar=eliminar)
        if enviado and form.is_valid():
            if guardar_bloque(bloque, form.cleaned_data, eliminar):
                titulo = "Bloque eliminado." if eliminar else "Bloque guardado."
                self.log_change(request, capitulo, f"{titulo} {bloque.uuid}")
                self.message_user(request, titulo)
                return redirect(volver if eliminar else f"{volver}#bloque-{bloque.orden}")
            form.add_error(None, "El capítulo ha cambiado. Vuelve a abrir el bloque antes de guardar.")

        return TemplateResponse(request, "fisicarm/editar.html", {
            **self.admin_site.each_context(request), "capitulo": capitulo, "bloque": bloque,
            "title": {"add": "Añadir bloque", "change": "Editar bloque", "delete": "Eliminar bloque"}[accion],
            "form": form, "eliminar": eliminar, "original": formato_seguro(bloque.contenido),
            "volver": volver + (f"#bloque-{bloque.orden}" if uid else ""),
        })

    def figura(self, request, uid):
        bloque = get_object_or_404(BloqueContenido, uuid=uid, tipo=BloqueContenido.Tipo.IMAGEN)
        if not self.has_view_permission(request, bloque.capitulo):
            raise PermissionDenied
        return views.archivo_figura(bloque)

    @admin.display(description="Situación", ordering="estado")
    def situacion(self, capitulo):
        # «Programado» se deduce de la fecha. Así no hace falta una tarea
        # en el servidor que cambie el estado cuando llegue la hora.
        if capitulo.estado == Capitulo.Estado.PUBLICADO and capitulo.fecha_publicacion > timezone.now():
            return "Programado"
        return capitulo.get_estado_display()
