"""Comparación editorial de solo lectura. Ningún resultado autoriza una escritura."""

from django.db.models import Q
from PIL import Image

from ..models import BloqueContenido, Capitulo, Experimento
from .exportador import leer_imagen, nombre_imagen
from .lector import leer_paquete
from .manifiesto import CAMPOS, codificar, huella, registro


def comparar(grupo, nueva, actual, base):
    """Una base de confianza procede del destino, nunca del paquete entrante."""
    if actual is None:
        if base:
            return "conflictos", "ya no existe en destino"
        return "altas", ""
    imagen = None
    if grupo == "bloques" and actual.imagen:
        try:
            imagen = nombre_imagen(leer_imagen(actual))
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
            return "conflictos", "figura de destino ausente o dañada"
    anterior = registro(grupo, actual, imagen)
    campos = [k for k in nueva if nueva[k] != anterior[k]]
    if not campos:
        return "coincidencias", ""
    diferencias = ", ".join(sorted(campos))
    if grupo == "bloques" and "capitulo" in campos:
        return "conflictos", "el bloque pertenece a otro capítulo"
    if not base:
        return "conflictos", f"sin base común ({diferencias})"
    if huella(codificar(anterior)) != base:
        return "conflictos", f"destino modificado desde la base ({diferencias})"
    return "cambios", diferencias


def simular(ruta, *, base_confirmada=None):
    """Comparar UUID, claves únicas y referencias externas sin abrir archivos para escritura.

    La fase 6.3 no dispone de historial persistente. El comando usa una base vacía.
    El argumento interno permite probar el caso de una revisión confirmada.
    """
    tablas = leer_paquete(ruta)
    base = base_confirmada or {}
    capitulos, fichas = tablas["capitulos"], tablas["experimentos"]
    # Incluir también a los propietarios actuales de slugs, módulos y posiciones.
    # Buscar solo por UUID ocultaría colisiones con registros distintos.
    temas = Capitulo.objects.filter(
        Q(uuid__in=capitulos) | Q(slug__in=[f["slug"] for f in capitulos.values()]))
    experimentos = Experimento.objects.filter(
        Q(uuid__in=fichas) | Q(slug__in=[f["slug"] for f in fichas.values()])
        | Q(modulo__in=[f["modulo"] for f in fichas.values()]))
    bloques = BloqueContenido.objects.filter(
        Q(capitulo__uuid__in=capitulos) | Q(uuid__in=tablas["bloques"])
    ).select_related("capitulo", "experimento")
    destino = {
        "capitulos": {str(c.uuid): c for c in temas},
        "experimentos": {str(e.uuid): e for e in experimentos},
        "bloques": {str(b.uuid): b for b in bloques},
    }
    propietarios = {}
    for grupo in ("capitulos", "experimentos"):
        for uid, objeto in destino[grupo].items():
            propietarios[grupo, "slug", objeto.slug] = uid
            if grupo == "experimentos":
                propietarios[grupo, "modulo", objeto.modulo] = uid
    posiciones = {(str(b.capitulo.uuid), b.orden): uid for uid, b in destino["bloques"].items()}

    informe = {g: {k: [] for k in ("altas", "coincidencias", "cambios", "conflictos")} for g in CAMPOS}
    avisos = []
    compartidas = set()
    for grupo in CAMPOS:
        for uid, fila in tablas[grupo].items():
            actual = destino[grupo].get(uid)
            estado, detalle = comparar(grupo, fila, actual, base.get(grupo, {}).get(uid))
            for clave in ("slug", "modulo"):
                if clave in fila and propietarios.get((grupo, clave, fila[clave]), uid) != uid:
                    estado, detalle = "conflictos", f"{clave} ocupado por otro UUID"
            if grupo == "bloques":
                posicion = fila["capitulo"], fila["orden"]
                if posiciones.get(posicion, uid) != uid:
                    estado, detalle = "conflictos", "posición ocupada por otro bloque"
                cap = destino["capitulos"].get(fila["capitulo"])
            else:
                cap = actual if grupo == "capitulos" else None
            if estado != "coincidencias":
                if cap and cap.estado == Capitulo.Estado.PUBLICADO:
                    avisos.append(f"{uid} afecta al capítulo publicado o programado {cap.slug}.")
                if grupo == "experimentos" and actual:
                    compartidas.add(uid)
                    if actual.publicado:
                        avisos.append(f"La ficha {actual.modulo} está publicada en el laboratorio.")
            informe[grupo][estado].append((uid, detalle))

    # Un cambio en una ficha reutilizada también afectaría a otros capítulos.
    enlaces = BloqueContenido.objects.filter(experimento__uuid__in=compartidas).exclude(
        capitulo__uuid__in=capitulos).values_list("experimento__modulo", "capitulo__slug")
    for modulo, slug in sorted(set(enlaces)):
        avisos.append(f"La ficha {modulo} también se usa en {slug}, fuera de la selección.")
    extras = set(destino["bloques"]) - set(tablas["bloques"])
    if extras:
        avisos.append(f"Bloques adicionales del destino que se conservarían: {len(extras)}.")
    return informe, avisos
