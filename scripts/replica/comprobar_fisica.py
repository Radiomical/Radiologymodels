"""Comprobaciones privadas de la réplica de Física RM."""
from base64 import b64encode
import json
import logging
import os
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.request import urlopen

import django


def comprobar():
    django.setup()
    from django.db import connection
    from django.urls import reverse
    from FISICARM.models import BaseTransferencia, BloqueContenido, Capitulo, Experimento
    from FISICARM.modulos import MODULOS
    from FISICARM.transferencia.aplicacion import aplicar
    from FISICARM.transferencia.exportador import carpeta_privada, exportar
    from FISICARM.transferencia.lector import cargar, exigir
    from FISICARM.transferencia.manifiesto import huella
    from FISICARM.transferencia.simulacion import revisar
    from scripts.verificar_transferencia import inventario, otras_tablas, sesion_otp, vistas

    logging.getLogger("django.request").setLevel(logging.ERROR)
    exigir(os.environ.get("ENSAYO_FISICA") == "1" and connection.settings_dict["HOST"] == "db",
           "Falta la réplica aislada.")
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_database(), current_user, current_setting('server_version_num')")
        exigir(cursor.fetchone() == ("ensayo", "ensayo", "180006"), "Destino inesperado.")
    exigir(not Capitulo.objects.exists(), "Se requiere un destino vacío.")
    raiz = carpeta_privada()
    ruta = raiz / "origen.zip"
    ruta.write_bytes(sys.stdin.buffer.read())
    datos = cargar(ruta)
    externas = otras_tablas()
    primera = revisar(datos)
    exigir(not primera.conflictos, "Hay conflictos en el destino de ensayo.")
    respaldo = aplicar(ruta, primera.codigo)
    exigir(respaldo and (respaldo / "operacion.json").is_file(), "Falta el respaldo.")
    segunda = revisar(datos)
    exigir(segunda.base_completa and not segunda.conflictos and not any(segunda.pendientes.values()),
           "Quedan cambios pendientes tras la aplicación.")
    estado = inventario(Path("MediaPrivada")), inventario(raiz)
    exigir(aplicar(ruta, segunda.codigo) is None and revisar(datos).codigo == segunda.codigo
           and estado == (inventario(Path("MediaPrivada")), inventario(raiz)), "La repetición alteró el destino.")
    exigir(otras_tablas() == externas, "La importación modificó otra aplicación.")
    copia, _ = exportar(list(Capitulo.objects.values_list("pk", flat=True)))
    exigir(cargar(copia) == datos, "El ZIP reexportado ha cambiado.")
    exigir(not Capitulo.objects.exclude(estado=Capitulo.Estado.BORRADOR).exists()
           and not Experimento.objects.filter(publicado=True).exists(), "El contenido debe quedar en borrador.")
    exigir(set(Experimento.objects.values_list("modulo", flat=True)) == set(MODULOS), "Catálogo incompleto.")

    # Probar rutas reales del servidor, incluido un archivo que sí existe en el almacén privado.
    imagen = BloqueContenido.objects.exclude(imagen="").first()
    privadas = ["/.local/transferencias/origen.zip", "/MediaPrivada/" + imagen.imagen.name,
                "/img/" + imagen.imagen.name]
    privadas.extend(reverse("fisicarm:capitulo", args=[cap.slug]) for cap in Capitulo.objects.all())
    privadas.extend(reverse("fisicarm:figura", args=[uid]) for uid in
                    BloqueContenido.objects.exclude(imagen="").values_list("uuid", flat=True))
    privadas.extend(reverse("fisicarm:experimento", args=[ficha.slug]) for ficha in Experimento.objects.all())
    for url in privadas:
        try:
            with urlopen("http://proxy:8080" + url, timeout=10):
                raise RuntimeError("Recurso privado accesible desde Nginx.")
        except HTTPError as error:
            exigir(error.code == 404, "Respuesta inesperada para una ruta privada.")
    fuentes = inventario(Path("static/fisicarm"))
    exigir(fuentes and fuentes == inventario(Path("/recursos/static/fisicarm")), "Estáticos incompletos.")
    for archivo, digest in fuentes.items():
        with urlopen("http://proxy:8080/static/fisicarm/" + archivo.as_posix(), timeout=10) as respuesta:
            exigir(huella(respuesta.read()) == digest, "Nginx entregó un recurso diferente.")
            if archivo.suffix == ".js":
                exigir(respuesta.headers.get_content_type() in ("application/javascript", "text/javascript"),
                       "Tipo MIME incorrecto para un módulo de JavaScript.")

    articulos, figuras = vistas()
    editor = sesion_otp()
    paginas, imagenes = {}, {}
    for cap in Capitulo.objects.all():
        url = reverse("admin:fisicarm_previa", args=[cap.pk])
        paginas[url] = editor.get(url).content.decode()
    for uid in figuras:
        url = reverse("admin:fisicarm_figura", args=[uid])
        imagenes[url] = b64encode(b"".join(editor.get(url).streaming_content)).decode()
    # Solo se devuelven las vistas por el canal privado de Docker. El informe guarda cifras.
    return dict(capitulos=len(paginas), bloques=BloqueContenido.objects.count(), imagenes=len(figuras),
                ecuaciones=BloqueContenido.objects.filter(tipo="ecuacion").count(), modulos=len(MODULOS),
                estaticos=len(fuentes), rutas_privadas=len(privadas), huellas=BaseTransferencia.objects.count(),
                tablas_ajenas=len(externas),
                articulos={str(k): v for k, v in articulos.items()}, figuras={str(k): v for k, v in figuras.items()},
                privado=dict(paginas=paginas, imagenes=imagenes, modulos=sorted(MODULOS)))


if __name__ == "__main__":
    print(json.dumps(comprobar()))
