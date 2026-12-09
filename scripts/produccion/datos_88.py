"""Plan exacto, conservación del esquema antiguo y transferencia privada. Ejecutar como usuario web."""
import json
import os
from pathlib import Path
import sys
import traceback

import django
from django.core.management import call_command
from django.db import connection, transaction
from django.db.migrations.executor import MigrationExecutor

from migraciones import columnas, filas, exigir, pendientes_revisadas

PASO = "conexión"


def revisar_plan(real):
    executor = MigrationExecutor(connection)
    executor.loader.check_consistent_history(connection)
    plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
    previstas = pendientes_revisadas()
    exigir(len(plan) == 28 and {(m.app_label, m.name) for m, inversa in plan if not inversa} == previstas,
           "Plan distinto.")
    if real:
        extra = set(executor.loader.applied_migrations) - set(executor.loader.disk_migrations)
        exigir(extra == {("django_plotly_dash", "0003_auto_20230611_0957")}, "Historial diferente.")
        with connection.cursor() as c:
            c.execute("SELECT count(*) FROM django_migrations")
            exigir(c.fetchone() == (105,) and len(columnas()) == 69, "Inventario diferente.")


def migrar_importar(ruta, real=True):
    global PASO
    from FISICARM.models import Capitulo, BloqueContenido, Experimento, BaseTransferencia
    from FISICARM.transferencia.aplicacion import aplicar
    from FISICARM.transferencia.lector import cargar
    from FISICARM.transferencia.simulacion import revisar
    PASO = "paquete"
    paquete = cargar(ruta)
    PASO = "plan"
    revisar_plan(real)
    antes = columnas()
    originales = filas(antes)
    PASO = "migraciones"
    # PostgreSQL puede revertir el DDL. Comprobar el esquema antes de confirmar el conjunto.
    with transaction.atomic(), connection.cursor() as c:
        c.execute("SET LOCAL lock_timeout='5s'")
        c.execute("SET LOCAL statement_timeout='60s'")
        call_command("migrate", interactive=False, verbosity=0)
        exigir(not MigrationExecutor(connection).migration_plan(
            MigrationExecutor(connection).loader.graph.leaf_nodes()), "Migraciones pendientes.")
        c.execute("""SELECT count(*) FROM information_schema.columns WHERE table_schema='public'
                     AND column_name='editor_origen' AND column_default LIKE %s""", ["'historico'::%"])
        exigir(c.fetchone() == (40,), "Faltan valores históricos.")
        actuales = filas(antes)
        for tabla, registros in originales.items():
            extensibles = {"django_migrations", "django_content_type", "auth_permission"}
            exigir(registros <= actuales[tabla] if tabla in extensibles else registros == actuales[tabla],
                   "Cambios en registros originales.")
        exigir(len(columnas()) == len(antes) + 5, "Tablas inesperadas.")
        PASO = "simulación"
        inicial = revisar(paquete)
        exigir(not inicial.conflictos and not Capitulo.objects.exists(), "Conflictos de destino.")
    print("28 migraciones confirmadas. 40 valores históricos y filas previas verificados.", flush=True)
    # El importador abre su propia transacción durable y conserva un diario de los archivos.
    PASO = "importación"
    externas = {t: v for t, v in columnas().items() if not t.lower().startswith("fisicarm_")}
    fuera = filas(externas)
    respaldo = aplicar(ruta, inicial.codigo)
    PASO = "conservación"
    final = revisar(paquete)
    exigir(respaldo and final.base_completa and not final.conflictos and not any(final.pendientes.values())
           and fuera == filas(externas), "Revisar contenido tras la transferencia.")
    resumen = [Capitulo.objects.count(), BloqueContenido.objects.count(),
               BloqueContenido.objects.exclude(imagen="").exclude(imagen=None).count(),
               Experimento.objects.count(), BaseTransferencia.objects.count()]
    exigir(resumen == [16, 1088, 89, 34, 1138] and not Capitulo.objects.exclude(estado="borrador").exists()
           and not Experimento.objects.filter(publicado=True).exists(), "Inventario editorial incorrecto.")
    print("Borradores, bloques, figuras, fichas privadas y huellas", resumen, flush=True)


def ejecutar():
    global PASO
    os.umask(0o077)
    django.setup()
    from django.conf import settings
    from FISICARM.transferencia.lector import cargar
    from django_otp.plugins.otp_totp.models import TOTPDevice
    from django.contrib.auth import get_user_model
    from django.urls import reverse
    exigir(settings.BASE_DIR == Path.cwd() and not settings.DEBUG
           and settings.DATABASES["default"]["OPTIONS"]["sslmode"] == "verify-full", "Perfil inesperado.")
    with connection.cursor() as c:
        c.execute("SELECT current_database(), current_user, current_setting('transaction_read_only')")
        bd, usuario, modo = c.fetchone()
        exigir(connection.pg_version == 180006 and modo == "on", "Revisar versión o lectura.")
        identidad = json.loads(sys.stdin.buffer.readline())
        exigir([bd, usuario, settings.DATABASES["default"]["HOST"]] == identidad, "Destino distinto.")
    PASO = "OTP y rutas"
    exigir(TOTPDevice.objects.filter(confirmed=True, user__is_active=True, user__is_staff=True).exists()
           and get_user_model().objects.filter(is_superuser=True, is_active=True).exists(), "Revisar OTP.")
    exigir(reverse("admin:index") == sys.argv[2], "Ruta de administración distinta.")
    ruta = Path(sys.argv[1])
    PASO = "validar ZIP y plan"
    cargar(ruta)
    revisar_plan(True)
    if "--aplicar" in sys.argv:
        # Habilitar únicamente esta sesión administrativa tras la copia y el cotejo del plan.
        with connection.cursor() as c:
            c.execute("SET default_transaction_read_only = off")
        migrar_importar(ruta)
    else:
        print("Base, TLS, OTP, paquete y plan de 28 migraciones verificados en lectura.")


if __name__ == "__main__":
    try:
        ejecutar()
    except Exception as error:
        print("Error controlado", PASO, type(error).__name__,
              [(Path(f.filename).name, f.lineno) for f in traceback.extract_tb(error.__traceback__)[-4:]])
        sys.exit(1)
