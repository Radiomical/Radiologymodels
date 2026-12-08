"""Registro cerrado de simuladores. Ninguna ruta procede de la base de datos."""

from dataclasses import dataclass

from django.conf import settings


@dataclass(frozen=True)
class Modulo:
    nombre: str
    plantilla: str
    script: str
    calculo: str
    recursos: tuple = ()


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


# Solo las claves enumeradas aquí se usan para construir rutas. El editor elige una ficha.
PRACTICAS = {
    "espectro": "De la señal al espectro",
    "inversion": "Inversión y punto de anulación",
    "nutacion": "Pulso de RF y nutación",
    "contraste": "Contraste con TR y TE",
    "gradiente": "Gradiente, frecuencia y fase",
    "espacio": "Frecuencias espaciales y reconstrucción",
    "difusion": "Difusión, valor b y ADC",
    "precesion": "Precesión y referencia rotatoria",
    "corte": "Selección de corte",
    "muestreo": "Resolución y muestreo",
}
for clave, nombre in PRACTICAS.items():
    recursos = ["experimentos/panel.js", "fisica/base.js"]
    if clave in ("espectro", "espacio"):
        recursos.append("fisica/fourier.js")
    MODULOS[clave] = Modulo(
        nombre, "fisicarm/experimentos/practica.html",
        f"fisicarm/js/experimentos/{clave}.js", f"fisicarm/js/fisica/{clave}.js",
        tuple(f"fisicarm/js/{ruta}" for ruta in recursos),
    )


def resolver(clave):
    """Un despliegue incompleto debe dejar el capítulo legible sin ejecutar el módulo."""
    modulo = MODULOS.get(clave)
    if modulo:
        base = settings.BASE_DIR
        archivos = (base / "FISICARM/templates" / modulo.plantilla,
                    base / "static" / modulo.script, base / "static" / modulo.calculo)
        if all(ruta.is_file() for ruta in archivos) and all(
            (base / "static" / ruta).is_file() for ruta in modulo.recursos
        ):
            return modulo
    return None
