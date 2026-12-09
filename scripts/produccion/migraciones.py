"""Ensayo 8.7 dentro de Docker sin red. Solo se devuelven contadores y estados."""
from collections import Counter
import hashlib
from io import BytesIO
import json
import logging
import os
import re
from pathlib import Path
import secrets
import subprocess as sp
import sys
from zipfile import ZipFile

import django

RAIZ = Path("/tmp/web")
INFORME = {}
PASO = "inicio"


def paso(nombre):
    global PASO
    PASO = nombre


def exigir(condicion, motivo):
    if not condicion:
        raise RuntimeError(motivo)


def ejecutar(*orden, datos=b""):
    return sp.run(orden, input=datos, stdout=sp.PIPE, stderr=sp.PIPE, check=True, timeout=600).stdout


def preparar_django(codigo, editorial):
    from ensayar_vm import HUELLA
    exigir(hashlib.sha256(codigo).hexdigest() == HUELLA, "Paquete de código distinto.")
    RAIZ.mkdir()
    with ZipFile(BytesIO(codigo)) as z:
        z.extractall(RAIZ)
    if "--compatibilidad" in sys.argv:
        base = Path("/pruebas/ampliacion")
        for archivo in base.rglob("*.py"):
            destino = RAIZ / archivo.relative_to(base)
            with destino.open("xb") as salida:
                salida.write(archivo.read_bytes())
    with ZipFile(BytesIO(editorial)) as z:
        for nombre in ("fisica.zip", "vistas.json"):
            (RAIZ / nombre).write_bytes(z.read(nombre))
    os.chdir(RAIZ)
    sys.path.insert(0, str(RAIZ))
    os.environ.update(CLAVE_PREVIA=secrets.token_urlsafe(48), RECURSOS_PREVIA="/tmp/static",
                      DJANGO_SETTINGS_MODULE="ajustes_previa")
    import ajustes_previa as ajustes
    # El perfil privado bloquea red y correo. Solo cambia el motor de la prueba.
    ajustes.MEDIA_ROOT = Path("/tmp/Media")
    ajustes.RESPALDOS_ARTICULOS = Path("/tmp/respaldos")
    ajustes.DATABASES = {"default": dict(ENGINE="django.db.backends.postgresql", NAME="ensayo",
                                         HOST="/tmp", USER="postgres", PORT="5432")}
    django.setup()


def verificar_destino():
    from django.db import connection
    with connection.cursor() as c:
        c.execute("""SELECT current_database(), current_user, current_setting('server_version_num'),
                     current_setting('data_directory'), current_setting('listen_addresses'),
                     inet_server_addr() IS NULL""")
        exigir(c.fetchone() == ("ensayo", "postgres", "180006", "/tmp/pgdata", "", True),
               "Se requiere PostgreSQL 18.6 temporal sin TCP.")


# El catálogo incluye también la migración de la biblioteca OTP, ausente en la VM antigua.
OTP = ("otp_totp", "0003_add_timestamps")


def pendientes_revisadas():
    from django.db.migrations.loader import MigrationLoader
    disco = MigrationLoader(None).disk_migrations
    propias = {k for k in disco if k[0] == "FISICARM" or k[1].endswith("_origen_editor")
               or k in {("TC", "0013_origen_editor_fisica"), ("TC", "0014_respaldo_fisica_tc")}}
    exigir(len(propias) == 19, "Revisar el catálogo de la candidata.")
    return propias | {OTP} | compatibles(disco)


def compatibles(disco):
    extras = {k for k in disco if k[1].endswith("_origen_postgresql")}
    exigir(len(extras) == (8 if "--compatibilidad" in sys.argv else 0), "Lote de compatibilidad incorrecto.")
    return extras


def sintetica():
    """Construir el esquema previo y restaurar un volcado real con datos inventados."""
    from django.db import connection
    from django.db.migrations.executor import MigrationExecutor
    executor = MigrationExecutor(connection)
    grafo = executor.loader.graph
    nuevas = pendientes_revisadas()
    objetivos = [clave for clave, nodo in grafo.node_map.items()
                 if clave not in nuevas and all(h.key in nuevas for h in nodo.children)]
    estado = executor.migrate(objetivos)
    estado.apps.get_model("AVANCE", "Escrito_Pensamiento").objects.create(
        title="Prueba de conservación", imagen="ensayo.png")
    connection.close()
    volcado = ejecutar("pg_dump", "-Fc", "ensayo")
    ejecutar("dropdb", "ensayo")
    ejecutar("createdb", "ensayo")
    return volcado


def columnas():
    from django.db import connection
    with connection.cursor() as c:
        c.execute("""SELECT table_name, column_name FROM information_schema.columns
                     WHERE table_schema='public' ORDER BY table_name, ordinal_position""")
        resultado = {}
        for tabla, campo in c:
            resultado.setdefault(tabla, []).append(campo)
        return resultado


def filas(esquema):
    """Comparar incluso registros duplicados sin exportar texto, usuarios ni sesiones."""
    from django.db import connection
    q = connection.ops.quote_name
    resultado = {}
    with connection.cursor() as c:
        for tabla, campos in esquema.items():
            proyeccion = ", ".join(map(q, campos))
            c.execute(f"SELECT sha256(convert_to(row_to_json(t)::text, 'UTF8')) "
                      f"FROM (SELECT {proyeccion} FROM {q(tabla)}) AS t")
            resultado[tabla] = Counter(bytes(h) for h, in c)
    return resultado


def migrar(real):
    from django.core.management import call_command
    from django.db import connection
    from django.db.migrations.executor import MigrationExecutor
    antes = columnas()
    originales = filas(antes)
    cuenta = lambda t: originales[t].total()
    resumen = (len(antes), cuenta("django_migrations"), cuenta("django_content_type"))
    INFORME.update(tablas=resumen[0], migraciones=resumen[1], tipos=resumen[2])
    if real:
        exigir(resumen == (69, 105, 93), "La copia no coincide con el inventario de 8.2.")
    paso("plan")
    executor = MigrationExecutor(connection)
    executor.loader.check_consistent_history(connection)
    plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
    INFORME["pendientes"] = len(plan)
    esperadas = pendientes_revisadas()
    aplicables = {(m.app_label, m.name) for m, atras in plan if not atras}
    antiguas = set(executor.loader.applied_migrations) - set(executor.loader.disk_migrations)
    # Solo identificadores técnicos de migración, nunca filas de los modelos de la web.
    etiquetas = [f"{app}.{nombre}" for app, nombre in sorted(antiguas)
                 if re.fullmatch(r"[a-zA-Z_][a-zA-Z_0-9]{0,62}", app)
                 and re.fullmatch(r"[0-9]{4}_[a-zA-Z_0-9]{1,120}", nombre)]
    INFORME.update(otp_fechas=OTP in aplicables, inesperadas=len(plan) - len(aplicables & esperadas),
                   faltan=len(esperadas - aplicables), fuera_del_grafo=len(antiguas), historial_extra=etiquetas)
    exigir(aplicables == esperadas and len(plan) == len(esperadas), "Revisar el plan de migraciones.")
    paso("migracion")
    call_command("migrate", interactive=False, verbosity=0)
    if "--compatibilidad" in sys.argv:
        from compatibilidad import comprobar_reversion
        paso("reversion")
        comprobar_reversion(INFORME, compatibles(executor.loader.disk_migrations))
    call_command("migrate", check_unapplied=True, interactive=False, verbosity=0)
    call_command("check", verbosity=0)
    paso("conservacion")
    # Las columnas nuevas quedan fuera de la primera comparación. Las comprobamos aparte.
    final = columnas()
    actual = filas(antes)
    ampliables = {"django_migrations", "django_content_type", "auth_permission"}
    for tabla, antiguas in originales.items():
        exigir(antiguas <= actual[tabla] if tabla in ampliables else antiguas == actual[tabla],
               "Cambios en filas previas.")
    historicos = 0
    with connection.cursor() as c:
        for tabla, campos in final.items():
            if "editor_origen" in campos:
                c.execute(f"SELECT count(*), count(*) FILTER (WHERE editor_origen IS DISTINCT FROM 'historico') "
                          f"FROM {connection.ops.quote_name(tabla)}")
                cantidad, errores = c.fetchone()
                exigir(not errores, "Origen editorial incorrecto.")
                historicos += cantidad
    INFORME.update(tablas_finales=len(final), historicos=historicos, filas_previas=sum(map(cuenta, antes)),
                   migraciones_finales=filas({"django_migrations": ["id"]})["django_migrations"].total())


def aplicaciones(medios):
    from django.apps import apps
    from django.db import models
    from django.test import Client
    from django.core.management import call_command
    nombres = ("AVANCE", "BUSCADORRX", "FISICARM", "MAS", "RM", "TC",
               "algoritmos", "blog", "cuestionario", "medicina", "placa")
    faltantes = set()
    referencias = set()
    ausencias = {}
    marcadores = set()
    for nombre in nombres:
        for modelo in apps.get_app_config(nombre).get_models():
            # SELECT de todas las columnas también en tablas vacías para detectar desajustes.
            list(modelo._base_manager.all()[:1])
            for campo in modelo._meta.fields:
                if isinstance(campo, models.FileField):
                    for valor in modelo._base_manager.values_list(campo.name, flat=True).iterator():
                        if valor:
                            digest = hashlib.sha256(valor.encode()).hexdigest()
                            # Algunos PDF opcionales guardan un literal de Django, p. ej. pdffrase.
                            if digest not in medios and campo.has_default() and valor == campo.default:
                                marcadores.add(digest)
                                continue
                            referencias.add(digest)
                            if digest not in medios:
                                faltantes.add(digest)
                                ausencias.setdefault(nombre, set()).add(digest)
    INFORME.update(marcadores=len(marcadores), ausencias={k: len(v) for k, v in ausencias.items()})
    INFORME.update(aplicaciones=len(nombres), medios_referidos=len(referencias), sin_archivo=len(faltantes))
    cliente = Client(raise_request_exception=False)
    rutas = ("/", "/indice/", "/buscadorrx/", "/contacto/", "/algoritmosdiagnosticos/TIRADS/",
             "/algoritmosdiagnosticos/ORADS/", "/post-radiologymodels/", "/Pensamiento_base/",
             "/fisica-rm/", "/fisica-rm/laboratorio/")
    fallos = [i for i, url in enumerate(rutas) if cliente.get(url).status_code != 200]
    INFORME.update(rutas_ok=len(rutas)-len(fallos), rutas_fallidas=fallos)
    call_command("collectstatic", interactive=False, verbosity=0)
    # Una ruta fallida debe constar en el resultado, aunque aún podamos ensayar el ZIP.


def transferir():
    from django.db import transaction
    from django.test import Client
    from django.urls import reverse
    from FISICARM.models import Capitulo, BloqueContenido, Experimento, BaseTransferencia
    from FISICARM.modulos import MODULOS
    from FISICARM.transferencia.aplicacion import aplicar
    from FISICARM.transferencia.exportador import exportar
    from FISICARM.transferencia.lector import cargar
    from FISICARM.transferencia.simulacion import revisar
    from verificar_transferencia import inventario, vistas

    ruta = RAIZ / "fisica.zip"
    datos = cargar(ruta)
    externas = {t: c for t, c in columnas().items() if not t.lower().startswith("fisicarm_")}
    originales = filas(externas)
    primera = revisar(datos)
    exigir(not primera.conflictos, "Conflictos de importación.")
    respaldo = aplicar(ruta, primera.codigo)
    exigir(respaldo and (respaldo / "operacion.json").is_file(), "Falta el respaldo.")
    exigir(filas(externas) == originales, "Cambios externos a Física RM.")
    paso("repeticion")
    segunda = revisar(datos)
    exigir(segunda.base_completa and not segunda.conflictos and not any(segunda.pendientes.values()),
           "Hay diferencias tras importar.")
    estado = filas(columnas()), inventario(RAIZ / "MediaPrivada"), inventario(RAIZ / ".local")
    exigir(aplicar(ruta, segunda.codigo) is None and estado == (
        filas(columnas()), inventario(RAIZ / "MediaPrivada"), inventario(RAIZ / ".local")), "Repetición con cambios.")
    copia, _ = exportar(list(Capitulo.objects.values_list("pk", flat=True)))
    exigir(cargar(copia) == datos, "Reexportación diferente.")
    exigir(not Capitulo.objects.exclude(estado="borrador").exists() and
           not Experimento.objects.filter(publicado=True).exists(), "Publicación inesperada.")
    exigir(set(Experimento.objects.values_list("modulo", flat=True)) == set(MODULOS), "Faltan módulos.")
    paso("vistas")
    # Deshacer altas temporales de OTP, sesiones y accesos al terminar la comparación.
    with transaction.atomic():
        cliente = Client()
        for slug in Experimento.objects.values_list("slug", flat=True):
            exigir(cliente.get(reverse("fisicarm:experimento", args=[slug])).status_code == 404, "Ficha visible.")
        referencias = json.loads((RAIZ / "vistas.json").read_bytes())
        paginas, figuras = vistas()
        for esperado, grupo in zip(referencias, (paginas, figuras)):
            exigir(esperado == json.loads(json.dumps({str(k): v for k, v in grupo.items()})), "Vista distinta.")
        transaction.set_rollback(True)
    exigir(filas(externas) == originales, "Cambios externos tras comprobar vistas.")
    INFORME.update(capitulos=len(paginas), figuras=len(figuras), bloques=BloqueContenido.objects.count(),
                   fichas=Experimento.objects.count(), huellas=BaseTransferencia.objects.count(),
                   externas=len(externas), ecuaciones=BloqueContenido.objects.filter(tipo="ecuacion").count())


def ejecutar_ensayo():
    os.umask(0o077)
    logging.disable(logging.CRITICAL)
    exigir(os.getuid() != 0 and set(os.listdir("/sys/class/net")) == {"lo"}, "Contenedor no aislado.")
    entrada = sys.stdin.buffer
    tamanos = json.loads(entrada.readline())
    codigo, editorial, medios, volcado, *extra = (entrada.read(n) for n in tamanos)
    exigir(len(extra) == int("--retorno" in sys.argv), "Paquete de retorno incorrecto.")
    real = sys.argv[1] == "copia"
    exigir(real == bool(volcado), "Origen incorrecto.")
    preparar_django(codigo, editorial)
    paso("postgresql")
    os.environ.update(PGHOST="/tmp", PGDATA="/tmp/pgdata")
    ejecutar("initdb", "-D", "/tmp/pgdata", "-A", "trust", "--encoding=UTF8", "--no-locale")
    ejecutar("pg_ctl", "-D", "/tmp/pgdata", "-l", "/tmp/pg.log", "-o", "-c listen_addresses='' -k /tmp", "-w", "start")
    try:
        ejecutar("createdb", "ensayo")
        verificar_destino()
        if not real:
            paso("sintetica")
            volcado = sintetica()
        paso("restauracion")
        ejecutar("pg_restore", "--single-transaction", "--exit-on-error", "--no-owner", "--no-acl",
                 "-d", "ensayo", datos=volcado)
        verificar_destino()
        migrar(real)
        paso("aplicaciones")
        aplicaciones(set(json.loads(medios)))
        paso("importacion")
        transferir()
        if extra:
            from retorno import ensayar
            paso("retorno")
            ensayar(extra[0], INFORME, paso, columnas, filas)
        paso("rutas" if INFORME["rutas_fallidas"] else "completo")
    finally:
        ejecutar("pg_ctl", "-D", "/tmp/pgdata", "-m", "fast", "-w", "stop")


if __name__ == "__main__":
    try:
        ejecutar_ensayo()
    except Exception as error:
        if sys.argv[1] == "sintetica":
            import traceback
            traceback.print_exc()
        INFORME["error"] = type(error).__name__
        import traceback
        INFORME["linea"] = [f.lineno for f in traceback.extract_tb(error.__traceback__)
                            if f.filename == __file__][-1]
    INFORME["paso"] = PASO
    print(json.dumps(INFORME), flush=True)
