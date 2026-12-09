"""Pruebas de escritura para Django 4.2 y 5.2 en la misma réplica desechable."""
import secrets

from django.apps import apps
from django.db import connection, transaction


def exigir(ok, motivo):
    if not ok:
        raise RuntimeError(motivo)


def validar_destino():
    with connection.cursor() as c:
        c.execute("""SELECT current_database(), current_setting('data_directory'),
                  current_setting('listen_addresses'), inet_server_addr() IS NULL""")
        exigir(c.fetchone() == ("ensayo", "/tmp/pgdata", "", True), "Destino de escritura incorrecto.")


def altas(tablas, antigua):
    """El ORM antiguo desconoce la columna. Consultarla por SQL después de cada INSERT."""
    validar_destino()
    modelos = [m for m in apps.get_models() if m._meta.db_table in tablas]
    exigir(len(modelos) == len(set(tablas)) == 40, "El conjunto de tablas no coincide.")
    esperado = "historico" if antigua else "tiptap"
    with transaction.atomic(), connection.cursor() as c:
        for modelo in modelos:
            conoce_campo = any(f.name == "editor_origen" for f in modelo._meta.fields)
            exigir(conoce_campo != antigua, "La prueba usa una versión incorrecta del modelo.")
            registro = modelo.objects.create(**({} if antigua else {"editor_origen": esperado}))
            tabla = connection.ops.quote_name(modelo._meta.db_table)
            pk = connection.ops.quote_name(modelo._meta.pk.column)
            c.execute(f"SELECT editor_origen FROM {tabla} WHERE {pk}=%s", [registro.pk])
            exigir(c.fetchone() == (esperado,), "Origen editorial incorrecto en " + tabla)
        transaction.set_rollback(True)
    return len(modelos)


def escribir_dash():
    """Ejercitar las secuencias reales, la FK y el estado. No crear un servidor Dash."""
    validar_destino()
    from django_plotly_dash.models import DashApp, StatelessApp
    marca = "ensayo-" + secrets.token_hex(12)
    with transaction.atomic():
        padre = StatelessApp.objects.create(app_name=marca)
        hija = DashApp.objects.create(stateless_app=padre, instance_name=marca)
        hija.base_state = '{"ensayo":true}'
        hija.save(update_fields=["base_state"])
        leida = DashApp.objects.select_related("stateless_app").get(pk=hija.pk)
        exigir(leida.stateless_app.app_name == marca and leida.base_state == hija.base_state,
               "Estado o relación de Dash incorrectos.")
        exigir(0 < padre.pk < 2**31 and 0 < hija.pk < 2**31, "Secuencia fuera del rango de ambos ORM.")
        hija.delete()
        padre.delete()
        exigir(not StatelessApp.objects.filter(app_name=marca).exists()
               and not DashApp.objects.filter(instance_name=marca).exists(), "Fallo de borrado en Dash.")
        transaction.set_rollback(True)
    return True


def comprobar_reversion(informe, nuevas):
    """Deshacer únicamente las ocho hojas y volver a aplicarlas en la base temporal."""
    from django.db.migrations.executor import MigrationExecutor

    validar_destino()
    executor = MigrationExecutor(connection)
    previas = [executor.loader.disk_migrations[k].dependencies[0] for k in nuevas]
    plan = executor.migration_plan(previas)
    exigir(len(plan) == 8 and all(atras and (m.app_label, m.name) in nuevas for m, atras in plan),
           "La reversión afectaría a otras migraciones.")
    executor.migrate(previas, plan=plan)
    with connection.cursor() as c:
        c.execute("""SELECT count(*) FROM information_schema.columns WHERE table_schema='public'
                     AND column_name='editor_origen' AND column_default IS NULL""")
        exigir(c.fetchone() == (40,), "La reversión no restauró las cuarenta columnas.")
    executor = MigrationExecutor(connection)
    objetivos = executor.loader.graph.leaf_nodes()
    plan = executor.migration_plan(objetivos)
    exigir(len(plan) == 8 and all(not atras and (m.app_label, m.name) in nuevas for m, atras in plan),
           "La reaplicación afectaría a otras migraciones.")
    executor.migrate(objetivos, plan=plan)
    informe["reversion_y_reaplicacion"] = len(plan)
