"""Metadatos editoriales de la biblioteca de Física RM."""

import uuid

from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db import models
from django.utils.deconstruct import deconstructible
from django.utils import timezone


class CapituloQuerySet(models.QuerySet):
    def publicados(self):
        """Selecciona los capítulos cuya fecha de publicación ya ha llegado."""
        return self.filter(
            estado=Capitulo.Estado.PUBLICADO, fecha_publicacion__lte=timezone.now()
        )


class Capitulo(models.Model):
    """Ficha editorial. Sus bloques se consultan mediante capitulo.bloques.all()."""

    class Estado(models.TextChoices):
        BORRADOR = "borrador", "Borrador"
        PUBLICADO = "publicado", "Publicado"

    # La clave primaria es local. El UUID se conserva al trasladar el capítulo
    # entre bases de datos, aunque cambie su número de fila.
    uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    titulo = models.CharField("título", max_length=200)
    slug = models.SlugField(
        "identificador de URL", max_length=220, unique=True,
        help_text="Se propone a partir del título. Cambiarlo después afectará a los enlaces.",
    )
    subtitulo = models.CharField("subtítulo", max_length=300, blank=True)
    resumen = models.TextField("resumen", blank=True)
    autor = models.CharField("autoría", max_length=200, blank=True)
    fuente_editorial = models.CharField(
        "fuente editorial", max_length=300, blank=True,
        help_text="Por ejemplo, el apartado del documento original usado como referencia.",
    )
    orden = models.PositiveIntegerField(
        "orden", default=10, help_text="Usa 10, 20, 30… para dejar espacio entre capítulos."
    )
    estado = models.CharField(
        "estado", max_length=10, choices=Estado.choices, default=Estado.BORRADOR
    )
    fecha_publicacion = models.DateTimeField(
        "fecha de publicación", default=timezone.now,
        help_text="En UTC. Un borrador permanece oculto. Una fecha futura programa la publicación.",
    )
    creado = models.DateTimeField("creado", auto_now_add=True)
    actualizado = models.DateTimeField("última modificación", auto_now=True)

    objects = CapituloQuerySet.as_manager()

    class Meta:
        verbose_name = "capítulo"
        verbose_name_plural = "capítulos"
        # Si dos capítulos comparten posición, el slug único deshace el empate
        # de la misma forma en las copias que comparten los mismos datos.
        ordering = ["orden", "slug"]

    def __str__(self):
        return self.titulo


@deconstructible
class AlmacenBorradores(FileSystemStorage):
    """Evita que las figuras de borradores se sirvan por la ruta pública /img/."""

    def __init__(self):
        super().__init__(location=settings.BASE_DIR / "MediaPrivada")

    def url(self, name):
        raise ValueError("Las imágenes de borrador requieren una vista autenticada.")


class BloqueContenido(models.Model):
    """Una unidad de lectura ordenada, con la figura original o el texto estructurado."""

    class Tipo(models.TextChoices):
        TEXTO = "texto", "Texto"
        EPIGRAFE = "epigrafe", "Epígrafe"
        IMAGEN = "imagen", "Imagen"
        TABLA = "tabla", "Tabla"
        ECUACION = "ecuacion", "Ecuación"
        BIBLIOGRAFIA = "bibliografia", "Bibliografía"

    uuid = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    capitulo = models.ForeignKey(Capitulo, related_name="bloques", on_delete=models.CASCADE)
    orden = models.PositiveIntegerField()
    tipo = models.CharField(max_length=12, choices=Tipo.choices)
    contenido = models.TextField(blank=True)
    imagen = models.ImageField(storage=AlmacenBorradores(), upload_to="fisicarm/", blank=True, max_length=180)
    texto_alternativo = models.CharField(max_length=500, blank=True)
    # La leyenda se ve al leer el capítulo. La descripción accesible sigue
    # siendo independiente para no repetir el pie en los lectores de pantalla.
    leyenda = models.CharField(max_length=500, blank=True)

    class Meta:
        ordering = ["orden", "pk"]
        verbose_name = "bloque de contenido"
        constraints = [
            models.UniqueConstraint(fields=["capitulo", "orden"], name="fisicarm_posicion_unica"),
        ]
