"""Registro cerrado de simuladores. Ninguna ruta procede de la base de datos."""

from dataclasses import dataclass

from django.conf import settings


@dataclass(frozen=True)
class Modulo:
    nombre: str
    plantilla: str
    script: str
    calculo: str


MODULOS = {
    "relajacion": Modulo(
        "Relajación T1 y T2",
        "fisicarm/experimentos/relajacion.html",
        "fisicarm/js/experimentos/relajacion.js",
        "fisicarm/js/fisica/relajacion.js",
    ),
    "eco": Modulo(
        "Eco de espín y T2*",
        "fisicarm/experimentos/eco.html",
        "fisicarm/js/experimentos/eco.js",
        "fisicarm/js/fisica/eco.js",
    ),
}


def resolver(clave):
    """Un despliegue incompleto debe dejar el capítulo legible sin ejecutar el módulo."""
    modulo = MODULOS.get(clave)
    if modulo:
        base = settings.BASE_DIR
        archivos = (base / "FISICARM/templates" / modulo.plantilla,
                    base / "static" / modulo.script, base / "static" / modulo.calculo)
        if all(ruta.is_file() for ruta in archivos):
            return modulo
    return None
