"""Operaciones internas de 7.9. Solo se ejecutan en el contenedor desechable."""
import hashlib
import json
import os
from pathlib import Path
import sys
from urllib.request import urlopen
from zipfile import ZipFile
from io import BytesIO

import django


def exigir(condicion, mensaje):
    if not condicion:
        raise RuntimeError(mensaje)


def huella(datos):
    return hashlib.sha256(datos).hexdigest()


def inventario():
    """Comparar tablas completas, esquema de columnas, secuencias y archivos sin exponer datos."""
    from django.db import connection
    tablas = {}
    with connection.cursor() as cursor:
        for nombre in connection.introspection.table_names():
            cursor.execute("SELECT * FROM " + connection.ops.quote_name(nombre))
            columnas = [c[0] for c in cursor.description]
            filas = sorted(huella(repr(fila).encode()) for fila in cursor.fetchall())
            tablas[nombre] = [len(filas), huella(repr((columnas, filas)).encode())]
        cursor.execute("SELECT sequencename, last_value FROM pg_sequences WHERE schemaname='public' ORDER BY 1")
        secuencias = huella(repr(cursor.fetchall()).encode())
    archivos = {}
    for carpeta in ("Media", "static"):
        raiz = Path("/recursos") / carpeta
        archivos[carpeta] = {p.relative_to(raiz).as_posix(): huella(p.read_bytes())
                              for p in raiz.rglob("*") if p.is_file()}
    return dict(tablas=tablas, secuencias=secuencias, **archivos)


def recursos(operacion):
    """El ZIP solo contiene archivos públicos sintéticos y estáticos de la réplica anterior."""
    raiz = Path("/recursos")
    if operacion == "copiar":
        memoria = BytesIO()
        with ZipFile(memoria, "w") as paquete:
            for grupo in ("static", "Media"):
                for p in (raiz / grupo).rglob("*"):
                    if p.is_file():
                        exigir(not p.is_symlink(), "Recurso enlazado inesperado.")
                        paquete.write(p, p.relative_to(raiz).as_posix())
        sys.stdout.buffer.write(memoria.getvalue())
        return
    # El destino moderno recoge estáticos desde su propio código. Así no hereda CKEditor.
    grupos = ("Media",) if operacion == "medios" else ("Media", "static")
    with ZipFile(BytesIO(sys.stdin.buffer.read())) as paquete:
        for nombre in paquete.namelist():
            if nombre.split("/")[0] not in grupos:
                continue
            destino = (raiz / nombre).resolve()
            exigir(raiz in destino.parents and not destino.exists(), "Ruta de recurso no admitida.")
            destino.parent.mkdir(parents=True, exist_ok=True)
            with destino.open("xb") as salida:
                salida.write(paquete.read(nombre))


def main():
    django.setup()
    from django.conf import settings
    from django.db import connection
    from TC.models import fisicatc

    exigir(os.environ.get("ENSAYO_79") == "1" and connection.settings_dict["HOST"] == "db"
           and str(settings.MEDIA_ROOT) == "/recursos/Media", "Se necesita la réplica privada.")
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_database(), current_user, current_setting('server_version_num')")
        exigir(cursor.fetchone() == ("ensayo", "ensayo", "180006"), "Base inesperada.")
    accion = sys.argv[1]
    if accion in ("copiar", "medios", "restaurar"):
        recursos(accion)
        return
    medio = Path("/recursos/Media/control79.png")
    titulo = "Control de recuperación 79"
    html = '<p style="margin-left:40px">Artículo <strong>histórico</strong></p>'
    if accion == "sembrar":
        exigir(not fisicatc.objects.exists(), "El origen debe estar vacío.")
        from PIL import Image
        Image.new("RGB", (37, 25), "teal").save(medio)
        fisicatc.objects.create(title=titulo, title2="Ensayo", contenido2=html, imagen1=medio.name)
    elif accion == "fallo":
        # Alterar solo el registro de control y su PNG en la versión candidata.
        exigir(os.environ.get("ENSAYO_FISICA") == "1", "No se puede alterar la referencia.")
        exigir(fisicatc.objects.filter(title=titulo).update(contenido2="<p>Fallo simulado</p>") == 1,
               "Falta el testigo de la prueba.")
        medio.write_bytes(b"fallo de ensayo")
    elif accion != "inventario":
        raise RuntimeError("Operación desconocida.")
    estado = inventario()
    if accion != "fallo":
        obj = fisicatc.objects.get(title=titulo)
        exigir(obj.contenido2 == html and obj.imagen1.name == medio.name, "Se perdió el histórico.")
        if os.environ.get("ENSAYO_FISICA") == "1":
            exigir(obj.editor_origen == "historico", "La migración desprotegió el histórico.")
            exigir(not any("ckeditor" in p.lower() for p in estado["static"]), "Estáticos antiguos.")
        with urlopen("http://proxy:8080/tc/fisica/%d/" % obj.pk, timeout=10) as respuesta:
            articulo = respuesta.read()
            exigir(html.encode() in articulo and b"/img/control79.png" in articulo, "Artículo incorrecto.")
        with urlopen("http://proxy:8080/img/control79.png", timeout=10) as respuesta:
            exigir(huella(respuesta.read()) == estado["Media"][medio.name], "Imagen incorrecta.")
    print(json.dumps(estado))


if __name__ == "__main__":
    main()
