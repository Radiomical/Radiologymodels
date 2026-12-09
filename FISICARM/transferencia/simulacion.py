"""Comparación de solo lectura y cálculo del identificador del informe revisado."""

from dataclasses import dataclass

from django.core import serializers
from django.db import connection
from django.db.models import Q
from PIL import Image

from ..models import BaseTransferencia, BloqueContenido, Capitulo, Experimento
from .exportador import leer_imagen, nombre_imagen
from .lector import cargar, validar_paquete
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


@dataclass
class Revision:
    """Instantánea del destino y de las decisiones que debe respetar la aplicación."""

    tablas: dict
    destino: dict
    base: dict
    informe: dict
    avisos: list
    respaldo: bytes
    codigo: str
    historial: bool

    @property
    def conflictos(self):
        return sum(len(estados["conflictos"]) for estados in self.informe.values())

    @property
    def pendientes(self):
        return {grupo: {uid for uid, _ in estados["altas"] + estados["cambios"]}
                for grupo, estados in self.informe.items()}

    @property
    def base_completa(self):
        return all(self.base[g].get(uid) == huella(codificar(fila))
                   for g, filas in self.tablas.items() for uid, fila in filas.items())


def revisar(paquete):
    """Volver a consultar el destino en cada revisión, sin confiar en el ZIP para la base."""
    tablas = validar_paquete(paquete)
    historial = BaseTransferencia._meta.db_table in connection.introspection.table_names()
    versiones = []
    base = {grupo: {} for grupo in CAMPOS}
    if historial:
        ids = [uid for filas in tablas.values() for uid in filas]
        versiones = list(BaseTransferencia.objects.filter(uuid__in=ids).order_by("grupo", "uuid"))
        for version in versiones:
            base[version.grupo][str(version.uuid)] = version.huella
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
                    estado, detalle = "conflictos", "capítulo publicado o programado"
                if grupo == "experimentos" and actual:
                    compartidas.add(uid)
                    if actual.publicado:
                        avisos.append(f"La ficha {actual.modulo} está publicada en el laboratorio.")
                        estado, detalle = "conflictos", "experimento publicado"
            informe[grupo][estado].append((uid, detalle))

    # Un cambio en una ficha reutilizada también afectaría a otros capítulos.
    enlaces = BloqueContenido.objects.filter(experimento__uuid__in=compartidas).values_list(
        "experimento__uuid", "experimento__modulo", "capitulo__uuid", "capitulo__slug", "capitulo__estado")
    for uid, modulo, cap_id, slug, estado in sorted(set(enlaces)):
        if str(cap_id) not in capitulos:
            avisos.append(f"La ficha {modulo} también se usa en {slug}, fuera de la selección.")
        if estado == Capitulo.Estado.PUBLICADO:
            cambios = informe["experimentos"]["cambios"]
            for cambio in list(cambios):
                if cambio[0] == str(uid):
                    cambios.remove(cambio)
                    informe["experimentos"]["conflictos"].append((str(uid), f"afecta al capítulo público {slug}"))
    extras = set(destino["bloques"]) - set(tablas["bloques"])
    if extras:
        avisos.append(f"Bloques adicionales del destino que se conservarían: {len(extras)}.")
    # Incluir metadatos de publicación y el historial local en la revisión.
    # La serialización de respaldo es privada y nunca se incorpora al ZIP.
    objetos = [destino[g][uid] for g in CAMPOS for uid in sorted(destino[g])]
    respaldo = serializers.serialize("json", objetos + versiones).encode("utf-8")
    identidad = [str(connection.settings_dict.get(k)) for k in ("ENGINE", "HOST", "PORT", "NAME")]
    codigo = huella(codificar([huella(paquete), identidad, huella(respaldo), informe, avisos, historial]))
    return Revision(tablas, destino, base, informe, avisos, respaldo, codigo, historial)


def simular(ruta):
    """Mantener la interfaz de la simulación sin crear copias ni registros."""
    revision = revisar(cargar(ruta))
    return revision.informe, revision.avisos
