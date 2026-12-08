"""Edición de capítulos en el administrador con OTP ya configurado en Webb."""

from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect
from django.template.response import TemplateResponse
from django.urls import path, reverse
from django.utils.html import format_html
from django.utils import timezone

from .edicion import guardar_bloque
from .forms import BloqueForm
from .lectura import formato_seguro
from .models import BloqueContenido, Capitulo


@admin.register(Capitulo)
class CapituloAdmin(admin.ModelAdmin):
    """Permite reorganizar varios capítulos sin abrir cada ficha."""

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
        return format_html('<a href="{}">Leer capítulo</a>', url)

    def leer(self, request, pk):
        capitulo = get_object_or_404(Capitulo, pk=pk)
        if not self.has_view_permission(request, capitulo):
            raise PermissionDenied
        bloques = list(capitulo.bloques.all())
        for bloque in bloques:
            if not bloque.imagen:
                bloque.formato = formato_seguro(bloque.contenido)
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
        # La extensión la decide clean_imagen tras comprobar el formato real.
        formato = "image/jpeg" if bloque.imagen.name.lower().endswith(".jpg") else "image/png"
        return FileResponse(bloque.imagen.open("rb"), content_type=formato)

    @admin.display(description="Situación", ordering="estado")
    def situacion(self, capitulo):
        # «Programado» se deduce de la fecha. Así no hace falta una tarea
        # en el servidor que cambie el estado cuando llegue la hora.
        if capitulo.estado == Capitulo.Estado.PUBLICADO and capitulo.fecha_publicacion > timezone.now():
            return "Programado"
        return capitulo.get_estado_display()
