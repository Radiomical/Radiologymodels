"""Ensayo local de extremo a extremo. Ejecutar con python -B -m scripts.verificar_transferencia."""

import logging
import os
import secrets
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import django

if __name__ == "__main__":
    os.environ["DJANGO_SETTINGS_MODULE"] = "Webb.settings_test"
    django.setup()
    # Los 404 de los borradores son el resultado que se está comprobando.
    logging.getLogger("django.request").setLevel(logging.ERROR)

from bs4 import BeautifulSoup
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.core.files.storage import FileSystemStorage
from django.core.management import call_command
from django.db import connection
from django.test import Client
from django.urls import reverse
from django_otp.oath import totp
from django_otp.plugins.otp_totp.models import TOTPDevice

from FISICARM.models import BaseTransferencia, BloqueContenido, Capitulo, Experimento
from FISICARM.modulos import resolver
from FISICARM.transferencia.aplicacion import aplicar
from FISICARM.transferencia.exportador import exportar
from FISICARM.transferencia.lector import cargar, exigir
from FISICARM.transferencia.manifiesto import huella
from FISICARM.transferencia.simulacion import revisar
from RM.models import fisicarm


def inventario(raiz):
    return {p.relative_to(raiz): huella(p.read_bytes()) for p in raiz.rglob("*") if p.is_file()}


def otras_tablas():
    """Comparar filas completas sin mostrar ni guardar datos de otras aplicaciones."""
    resultado = {}
    for nombre in connection.introspection.table_names():
        if nombre.lower().startswith("fisicarm_"):
            continue
        tabla = connection.ops.quote_name(nombre)
        # El cursor de Django permite repetir la comprobación en PostgreSQL.
        with connection.cursor() as cursor:
            cursor.execute(f"SELECT * FROM {tabla}")
            resultado[nombre] = sorted(huella(repr(fila).encode()) for fila in cursor)
    return resultado


def sesion_otp():
    """El usuario y su segundo factor solo existen en la base aislada del ensayo."""
    clave = secrets.token_urlsafe()
    usuario = get_user_model().objects.create_superuser(username=secrets.token_hex(12), password=clave)
    dispositivo = TOTPDevice.objects.create(user=usuario, name="Ensayo temporal")
    cliente = Client()
    respuesta = cliente.post(reverse("admin:login"), {
        "username": usuario.username, "password": clave,
        "otp_device": dispositivo.persistent_id,
        "otp_token": str(totp(dispositivo.bin_key)).zfill(6),
        "next": reverse("admin:FISICARM_capitulo_changelist"),
    })
    exigir(respuesta.status_code == 302, "Falló la autenticación OTP de ensayo.")
    return cliente


def vistas():
    """Comparar el artículo y los módulos, descontando solo la visibilidad de cada ficha."""
    editor, anonimo = sesion_otp(), Client()
    paginas, figuras = {}, {}
    for cap in Capitulo.objects.all():
        ruta = reverse("admin:fisicarm_previa", args=[cap.pk])
        exigir(anonimo.get(ruta).status_code == 302, "Vista previa sin protección.")
        publica = reverse("fisicarm:capitulo", args=[cap.slug])
        exigir(anonimo.get(publica).status_code == 404, "Capítulo de ensayo visible.")
        respuesta = editor.get(ruta)
        exigir(respuesta.status_code == 200, "No se pudo leer una vista previa.")
        pagina = BeautifulSoup(respuesta.content, "html.parser")
        articulo = pagina.select_one("article.article")
        bloques = list(cap.bloques.select_related("experimento"))
        exigir(len(articulo.select(".rm-texto > div")) == len(bloques), "Faltan bloques en la vista.")
        for bloque in bloques:
            if bloque.experimento_id:
                panel = articulo.find(id=f"experimento-{bloque.uuid}")
                exigir(panel and panel.select_one(".rm-sim"), "Simulador ausente.")
                enlace = panel.select_one(".sim-link")
                aviso = panel.select_one('p[role="alert"]')
                if bloque.experimento.publicado:
                    url = reverse("fisicarm:experimento", args=[bloque.experimento.slug])
                    exigir(enlace and enlace["href"] == url and not aviso, "Enlace de ficha incorrecto.")
                    enlace.decompose()
                else:
                    exigir(not enlace and aviso and "en borrador" in aviso.text, "Aviso privado incorrecto.")
                    aviso.decompose()
            if bloque.imagen:
                privada = reverse("admin:fisicarm_figura", args=[bloque.uuid])
                exigir(articulo.find("img", src=privada), "Falta una referencia de imagen.")
                exigir(anonimo.get(privada).status_code == 302, "Figura privada sin protección.")
                url = reverse("fisicarm:figura", args=[bloque.uuid])
                exigir(anonimo.get(url).status_code == 404, "Figura de borrador visible.")
                imagen = editor.get(privada)
                exigir(imagen.status_code == 200, "Figura inaccesible con OTP.")
                # El cliente de pruebas cierra la respuesta al terminar la lectura.
                figuras[bloque.uuid] = huella(b"".join(imagen.streaming_content))
                exigir(imagen.closed, "El cliente dejó abierta la figura.")
        modulos = [s["src"] for s in pagina.select('script[type="module"][src]')]
        esperados = {resolver(b.experimento.modulo).script for b in bloques if b.experimento_id}
        exigir(all(sum(src.endswith(js) for src in modulos) == 1 for js in esperados),
               "Falta un módulo de simulación o se carga más de una vez.")
        # Al retirar avisos o enlaces quedan saltos de línea contiguos distintos.
        # El HTML del ZIP se contrasta además byte por byte al reexportarlo.
        pagina_limpia = BeautifulSoup(str(articulo), "html.parser")
        paginas[cap.uuid] = (huella(pagina_limpia.encode()), modulos)
    return paginas, figuras


def ensayo(temporal):
    # La conexión de Django jamás apunta al fichero editorial. Cargar una copia
    # de SQLite en memoria permite ejercitar Admin sin guardar sesiones reales.
    connection.ensure_connection()
    db = connection.connection
    exigir(connection.vendor == "sqlite" and db.execute("PRAGMA database_list").fetchall() == [(0, "main", "")],
           "Se requiere una base SQLite exclusivamente en memoria.")
    origen = settings.BASE_DIR / ".local" / "radiologymodels.sqlite3"
    medios = settings.BASE_DIR / "MediaPrivada"
    inicial = huella(origen.read_bytes()), inventario(medios)

    # Guardar el destino recién migrado antes de cargar el origen en la misma
    # conexión. La PK del registro histórico de RM es ajena al nuevo catálogo.
    call_command("migrate", interactive=False, verbosity=0)
    fisicarm.objects.create(title="Entrada histórica de ensayo")
    with closing(sqlite3.connect(":memory:")) as destino:
        db.backup(destino)
        with closing(sqlite3.connect(origen.as_uri() + "?mode=ro", uri=True)) as fuente:
            fuente.backup(db)
        ContentType.objects.clear_cache()
        ids = list(Capitulo.objects.values_list("pk", flat=True))
        exigir(ids and not Capitulo.objects.exclude(estado="borrador").exists(),
               "Este ensayo requiere una biblioteca de borradores.")
        paquete, indice = exportar(ids)
        previas, imagenes = vistas()
        print(f"Origen: {len(previas)} capítulos y {len(imagenes)} figuras verificadas con OTP.")
        print("Bloques por tipo:", {tipo: BloqueContenido.objects.filter(tipo=tipo).count()
                                    for tipo in BloqueContenido.Tipo.values})
        destino.backup(db)
        ContentType.objects.clear_cache()

    campo = BloqueContenido._meta.get_field("imagen")
    almacen = FileSystemStorage(temporal / "privado")
    with patch.object(campo, "storage", almacen):
        externas = otras_tablas()
        datos = cargar(paquete)
        primera = revisar(datos)
        exigir(not primera.conflictos, "Hay conflictos en el destino de ensayo.")
        respaldo = aplicar(paquete, primera.codigo)
        exigir(respaldo and (respaldo / "operacion.json").is_file(), "Falta el respaldo.")
        exigir(otras_tablas() == externas, "La importación modificó otra aplicación.")
        exigir(db.execute("PRAGMA integrity_check").fetchone() == ("ok",)
               and not db.execute("PRAGMA foreign_key_check").fetchall(),
               "SQLite detectó un problema de integridad tras la importación.")
        segunda = revisar(datos)
        exigir(segunda.base_completa and not segunda.conflictos and not any(segunda.pendientes.values()),
               "El destino difiere del paquete.")
        estado = db.serialize(), inventario(temporal)
        exigir(aplicar(paquete, segunda.codigo) is None, "La reimportación escribió datos.")
        exigir(estado == (db.serialize(), inventario(temporal)), "La segunda aplicación alteró el destino.")
        exigir(otras_tablas() == externas, "La segunda importación modificó otra aplicación.")
        print(f"Sin cambios en {len(externas)} tablas externas con {sum(map(len, externas.values()))} filas.")
        exigir(not Capitulo.objects.exclude(estado="borrador").exists(), "Capítulo publicado por error.")
        exigir(not Experimento.objects.filter(publicado=True).exists(), "Ficha publicada por error.")
        anonimo = Client()
        for ficha in Experimento.objects.all():
            url = reverse("fisicarm:experimento", args=[ficha.slug])
            exigir(anonimo.get(url).status_code == 404, "Ficha de ensayo accesible.")
        copia, _ = exportar(list(Capitulo.objects.values_list("pk", flat=True)))
        exigir(cargar(copia) == datos, "La reexportación difiere del original.")
        nuevas, figuras = vistas()
        exigir(imagenes == figuras, "Cambió el contenido de alguna figura servida.")
        exigir(previas == nuevas, "Cambió el artículo o la lista de módulos de una vista previa.")
        total = sum(len(filas) for filas in indice["registros"].values())
        exigir(BaseTransferencia.objects.count() == total, "Número de huellas inesperado.")
        print(f"Destino: {total} huellas, {BloqueContenido.objects.count()} bloques y "
              f"{Experimento.objects.count()} fichas. Segunda aplicación sin cambios.")
    exigir(inicial == (huella(origen.read_bytes()), inventario(medios)), "El origen ha cambiado.")
    print("OK. ZIP idéntico, vistas y permisos comprobados. Origen intacto.")


def main():
    with TemporaryDirectory() as carpeta:
        temporal = Path(carpeta)
        with patch("FISICARM.transferencia.exportador.carpeta_privada", return_value=temporal), \
                patch("FISICARM.transferencia.aplicacion.carpeta_privada", return_value=temporal):
            ensayo(temporal)


if __name__ == "__main__":
    main()
