"""Escritura atómica de los bloques ordenados de un capítulo."""

from django.db import transaction
from django.db.models import F
from django.utils import timezone

from .models import BloqueContenido, Capitulo


@transaction.atomic
def guardar_bloque(bloque, datos, eliminar=False):
    """Devuelve False si otra pestaña guardó el capítulo después de abrir la ficha."""
    # La comparación y la escritura son una sola sentencia, también en SQLite.
    actualizado = Capitulo.objects.filter(
        pk=bloque.capitulo_id, actualizado=bloque.capitulo.actualizado,
    )
    if datos["version"] != bloque.capitulo.actualizado.isoformat() or not actualizado.update(
        actualizado=timezone.now()
    ):
        return False

    bloques = list(bloque.capitulo.bloques.only("pk", "orden"))
    maximo = max((b.orden for b in bloques), default=0)
    bloques = [b for b in bloques if b.pk != bloque.pk]
    if eliminar:
        bloque.delete()
    else:
        bloques.insert(datos["posicion"] - 1, bloque)
        for campo in ("contenido", "texto_alternativo", "imagen", "leyenda", "experimento"):
            if campo in datos and datos[campo] is not None:
                setattr(bloque, campo, datos[campo])
        if "bibliografia" in datos:
            bloque.tipo = (BloqueContenido.Tipo.BIBLIOGRAFIA if datos["bibliografia"]
                           else BloqueContenido.Tipo.TEXTO)

    # Antes de ocupar una posición, apartamos las filas que se van a mover.
    # Así un intercambio 10 ↔ 20 nunca viola la unicidad (capítulo, orden).
    cambios = []
    for orden, actual in enumerate(bloques, start=1):
        if actual.orden != orden * 10:
            actual.orden = orden * 10
            if actual.pk:
                cambios.append(actual)
    if cambios:
        margen = max(maximo, len(bloques) * 10) + 1
        BloqueContenido.objects.filter(pk__in=[b.pk for b in cambios]).update(orden=F("orden") + margen)
        BloqueContenido.objects.bulk_update(cambios, ["orden"])
    if not eliminar:
        bloque.save()
    return True
