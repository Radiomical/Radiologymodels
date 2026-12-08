"""Biblioteca pública y presentación compartida con la vista previa de Admin."""

from html import unescape

from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.utils.html import strip_tags
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from .lectura import formato_seguro
from .models import BloqueContenido, Capitulo, Experimento
from .modulos import MODULOS, resolver


def _pagina(request, plantilla, contexto, previa):
    contexto["vista_previa_rm"] = previa
    respuesta = render(request, plantilla, contexto)
    if previa:
        # Evitar que una visita a una referencia externa revele la ruta de Admin.
        respuesta["Referrer-Policy"] = "no-referrer"
        respuesta["X-Robots-Tag"] = "noindex, nofollow"
    return respuesta


def biblioteca(request, capitulos, previa=False):
    for capitulo in capitulos:
        capitulo.enlace = enlace_capitulo(capitulo, previa)
    return _pagina(request, "fisicarm/inicio.html", {"capitulos": capitulos}, previa)


def enlace_capitulo(capitulo, previa):
    if previa:
        return reverse("admin:fisicarm_previa", args=[capitulo.pk])
    return reverse("fisicarm:capitulo", args=[capitulo.slug])


def preparar_bloques(capitulo):
    """El lector público y Admin aplican el mismo filtro a los datos del editor."""
    bloques = list(capitulo.bloques.select_related("experimento"))
    for bloque in bloques:
        if bloque.experimento_id:
            bloque.simulador = resolver(bloque.experimento.modulo)
        elif not bloque.imagen:
            bloque.formato = formato_seguro(bloque.contenido)
    return bloques


def lector(request, capitulos, slug, previa=False):
    # La misma selección ordenada determina si el capítulo existe para este
    # visitante y cuáles son sus vecinos. Así se omiten los títulos ocultos.
    for indice, capitulo in enumerate(capitulos):
        if capitulo.slug == slug:
            break
    else:
        raise Http404

    anterior = capitulos[indice - 1] if indice else None
    siguiente = capitulos[indice + 1] if indice + 1 < len(capitulos) else None
    for vecino in (anterior, siguiente):
        if vecino:
            vecino.enlace = enlace_capitulo(vecino, previa)
    bloques = preparar_bloques(capitulo)
    # Varias apariciones comparten la descarga, pero no los controles.
    scripts = set()
    for bloque in bloques:
        if bloque.experimento_id and bloque.simulador and (previa or bloque.experimento.publicado):
            bloque.mostrar_simulador = True
            scripts.add(bloque.simulador.script)
    epigrafes = [b for b in bloques if b.tipo == BloqueContenido.Tipo.EPIGRAFE]
    for bloque in epigrafes:
        bloque.titulo = unescape(strip_tags(bloque.contenido))
    return _pagina(request, "fisicarm/capitulo.html", {
        "capitulo": capitulo, "bloques": bloques, "epigrafes": epigrafes,
        "anterior": anterior, "siguiente": siguiente,
        "posicion": indice + 1, "total": len(capitulos),
        "biblioteca": reverse("admin:fisicarm_biblioteca" if previa else "fisicarm:inicio"),
        "figura_publica": not previa,
        "scripts_experimentos": sorted(scripts), "lector_rm": True,
    }, previa)


@never_cache
@require_safe
def laboratorio(request):
    fichas = Experimento.objects.filter(publicado=True, modulo__in=MODULOS)
    return render(request, "fisicarm/laboratorio.html", {
        "experimentos": [ficha for ficha in fichas if resolver(ficha.modulo)],
    })


@never_cache
@require_safe
def experimento(request, slug):
    ficha = get_object_or_404(Experimento, publicado=True, slug=slug)
    modulo = resolver(ficha.modulo)
    if not modulo:
        raise Http404
    return render(request, "fisicarm/experimento.html", {
        "experimento": ficha, "simulador": modulo, "scripts_experimentos": [modulo.script],
    })


# La visibilidad puede cambiar al llegar la fecha de publicación o al retirar
# un capítulo. No reutilizamos una respuesta anterior para decidir el acceso.
@never_cache
@require_safe
def inicio(request):
    return biblioteca(request, Capitulo.objects.publicados().only("slug", "titulo", "subtitulo"))


@never_cache
@require_safe
def capitulo(request, slug):
    return lector(request, list(Capitulo.objects.publicados().defer("fuente_editorial")), slug)


def archivo_figura(bloque):
    if not bloque.imagen:
        raise Http404
    try:
        archivo = bloque.imagen.open("rb")
    except FileNotFoundError as error:
        raise Http404 from error
    formato = "image/jpeg" if bloque.imagen.name.lower().endswith(".jpg") else "image/png"
    return FileResponse(archivo, content_type=formato)


@never_cache
@require_safe
def figura(request, uid):
    # El UUID identifica la figura, pero no concede acceso a su archivo privado.
    bloque = get_object_or_404(
        BloqueContenido, uuid=uid, tipo=BloqueContenido.Tipo.IMAGEN,
        capitulo__in=Capitulo.objects.publicados(),
    )
    return archivo_figura(bloque)
