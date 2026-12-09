"""Ejecutar solo con Python 3.8 de la réplica y la base temporal migrada."""
import json
import os
import sys
from unittest.mock import patch

import django


def probar():
    django.setup()
    from django.apps import apps
    from django.db import connection, IntegrityError, transaction
    from django.test import Client
    from AVANCE.models import Escrito_Pensamiento as Entrada

    with connection.cursor() as c:
        c.execute("""SELECT current_database(), current_setting('data_directory'),
                  current_setting('listen_addresses'), inet_server_addr() IS NULL""")
        if c.fetchone() != ("ensayo", "/tmp/pgdata", "", True) or os.listdir("/sys/class/net") != ["lo"]:
            raise RuntimeError("Destino incorrecto.")
    if sys.version_info[:3] != (3, 8, 10) or django.get_version() != "4.2.11":
        raise RuntimeError("Versión histórica incorrecta.")
    modelos = list(apps.get_models())
    for modelo in modelos:
        list(modelo._base_manager.all()[:1])
    cliente = Client(raise_request_exception=False)
    rutas = ("/", "/indice/", "/buscadorrx/", "/contacto/", "/algoritmosdiagnosticos/TIRADS/",
             "/algoritmosdiagnosticos/ORADS/", "/post-radiologymodels/", "/Pensamiento_base/")
    # La versión histórica llama al portal de terceros incluso sin configurar. Simular una lista vacía.
    with patch("cuestionario.views.requests.get") as portal:
        portal.return_value.status_code = 200
        portal.return_value.json.return_value = []
        fallos = [i for i, url in enumerate(rutas) if cliente.get(url, secure=True).status_code != 200]
        if not portal.called:
            raise RuntimeError("No se ejercitó el portal simulado.")
    # Usar una entrada Tiptap artificial creada por Django 5.2, nunca editar una del propietario.
    datos = json.loads(sys.stdin.buffer.read())
    with transaction.atomic():
        entrada = Entrada.objects.get(pk=datos["pk"], title=datos["marca"])
        if entrada.Texto != datos["html"]:
            raise RuntimeError("La lectura de HTML difiere.")
        entrada.title = "Modificación temporal"
        entrada.save()
        entrada.refresh_from_db()
        if entrada.title != "Modificación temporal":
            raise RuntimeError("Falló la actualización.")
        transaction.set_rollback(True)
    alta = True
    try:
        with transaction.atomic():
            Entrada.objects.create(title="Alta desde Django 4.2", imagen="ensayo.png")
            transaction.set_rollback(True)
    except IntegrityError as error:
        # Solo clasificar el fallo concreto de columna obligatoria sin valor predeterminado.
        causa = error.__cause__
        if causa.pgcode != "23502" or causa.diag.column_name != "editor_origen":
            raise
        alta = False
    extras = {}
    if "tablas" in datos:
        from compatibilidad import altas, escribir_dash
        extras["altas_historicas"] = altas(datos["tablas"], antigua=True)
        extras["escritura_dash"] = escribir_dash()
    else:
        # Demostración reversible, no es una migración ni se aplica en Azure.
        # Solo se toca la tabla del ejemplo. Un rollback devuelve la definición y las filas iniciales.
        tabla = connection.ops.quote_name(Entrada._meta.db_table)
        with transaction.atomic(), connection.cursor() as c:
            c.execute(f"ALTER TABLE {tabla} ALTER COLUMN editor_origen SET DEFAULT 'historico'")
            creada = Entrada.objects.create(title="Alta temporal", imagen="ensayo.png")
            c.execute(f"SELECT editor_origen FROM {tabla} WHERE id=%s", [creada.pk])
            if c.fetchone() != ("historico",):
                raise RuntimeError("Revisar el origen asignado.")
            transaction.set_rollback(True)
    dash = {m._meta.model_name: m._meta.pk.db_type(connection)
            for m in apps.get_app_config("django_plotly_dash").get_models()}
    print(json.dumps(dict(modelos=len(modelos), rutas=len(rutas), fallos=fallos, actualizacion=True,
                          lectura_tiptap=True, alta=alta, alta_default=True, portal_simulado=True, dash_anterior=dash, **extras)))


if __name__ == "__main__":
    probar()
