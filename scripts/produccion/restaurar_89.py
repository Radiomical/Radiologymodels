"""Recuperar en tmpfs la versión instalada, sus figuras y la base posterior a la migración."""
import hashlib
import io
import json
import os
from pathlib import Path
import secrets
import sys
from zipfile import ZipFile

import django
import migraciones as m


def comprobar(medios):
    from django.db import connection
    from django.db.migrations.executor import MigrationExecutor
    from FISICARM.models import Capitulo, BloqueContenido, Experimento, BaseTransferencia
    from FISICARM.transferencia.exportador import leer_imagen
    from PIL import Image
    motor = MigrationExecutor(connection)
    motor.loader.check_consistent_history(connection)
    m.exigir(not motor.migration_plan(motor.loader.graph.leaf_nodes()), "Migraciones pendientes.")
    with connection.cursor() as c:
        c.execute("SELECT count(*) FROM django_migrations")
        migraciones = c.fetchone()[0]
    figuras = 0
    for bloque in BloqueContenido.objects.exclude(imagen=""):
        if bloque.imagen:
            with Image.open(io.BytesIO(leer_imagen(bloque))) as imagen:
                imagen.verify()
            figuras += 1
    m.INFORME.update(tablas=len(m.columnas()), migraciones=migraciones, capitulos=Capitulo.objects.count(),
                     publicados=Capitulo.objects.publicados().count(),
                     bloques=BloqueContenido.objects.count(), figuras=figuras, fichas=Experimento.objects.count(),
                     visibles=Experimento.objects.filter(publicado=True).count(), huellas=BaseTransferencia.objects.count())
    # Las referencias privadas de los bloques ya se comprobaron contra sus bytes.
    medios.update(hashlib.sha256(n.encode()).hexdigest() for n in
                  BloqueContenido.objects.exclude(imagen="").values_list("imagen", flat=True) if n)
    m.aplicaciones(medios)
    m.exigir(not m.INFORME["rutas_fallidas"] and not m.INFORME["sin_archivo"], "Revisar rutas y medios.")


def ensayar_publicacion():
    """Reproducir la selección del autor solo en PostgreSQL desechable y revertirla."""
    from django.db import transaction
    from django.test import Client
    from django.urls import reverse
    from django.utils import timezone
    from FISICARM.models import Capitulo, Experimento, BloqueContenido

    m.verificar_destino()
    with transaction.atomic():
        if Capitulo.objects.count() == 16:
            prueba = Capitulo.objects.get(slug="prueba-de-ddicion")
            m.exigir(prueba.bloques.count() == 3 and prueba.bloques.exclude(imagen="").count() == 1,
                     "El capítulo de prueba difiere.")
            prueba.delete()
            Capitulo.objects.update(estado=Capitulo.Estado.PUBLICADO, fecha_publicacion=timezone.now())
            Experimento.objects.update(publicado=True)
        capitulos = Capitulo.objects.publicados()
        fichas = Experimento.objects.filter(publicado=True)
        figuras = BloqueContenido.objects.exclude(imagen="")
        m.exigir((capitulos.count(), fichas.count(), figuras.count(), BloqueContenido.objects.count())
                 == (15, 34, 88, 1085), "Selección editorial diferente.")
        cliente = Client()
        for nombre, filas, campo in (("capitulo", capitulos, "slug"), ("experimento", fichas, "slug"),
                                     ("figura", figuras, "uuid")):
            for clave in filas.values_list(campo, flat=True):
                respuesta = cliente.get(reverse("fisicarm:" + nombre, args=[clave]))
                m.exigir(respuesta.status_code == 200, "Fallo en " + nombre)
                # El cliente de Django cierra la respuesta al consumirla. Un segundo
                # cierre emitiría request_finished dentro de la transacción de prueba.
                if respuesta.streaming:
                    m.exigir(sum(map(len, respuesta.streaming_content)) > 0, "Figura vacía.")
        transaction.set_rollback(True)
    m.exigir(Capitulo.objects.count() == m.INFORME["capitulos"], "No se revirtió la prueba.")
    m.INFORME["rutas_publicacion"] = 15 + 34 + 88


def restaurar():
    os.umask(0o077)
    m.exigir(os.listdir("/sys/class/net") == ["lo"] and not Path("/tmp/pgdata").exists(), "Solo Docker.")
    entrada = sys.stdin.buffer
    tamano, medios = json.loads(entrada.readline())
    with ZipFile(io.BytesIO(entrada.read(tamano))) as z:
        for nombre in z.namelist():
            if nombre.startswith("codigo-6f09ee4/"):
                destino = m.RAIZ / nombre.split("/", 1)[1]
                m.exigir(destino.resolve().is_relative_to(m.RAIZ), "Ruta inválida.")
                destino.parent.mkdir(parents=True, exist_ok=True)
                with destino.open("xb") as f:
                    f.write(z.read(nombre))
    os.chdir(m.RAIZ)
    sys.path.insert(0, str(m.RAIZ))
    os.environ.update(CLAVE_PREVIA=secrets.token_urlsafe(64), RECURSOS_PREVIA="/tmp/static",
                      DJANGO_SETTINGS_MODULE="ajustes_previa", PGHOST="/tmp", PGDATA="/tmp/pgdata")
    import ajustes_previa as ajustes
    ajustes.DATABASES = {"default": dict(ENGINE="django.db.backends.postgresql", NAME="ensayo",
                                         HOST="/tmp", USER="postgres", PORT="5432")}
    django.setup()
    m.ejecutar("initdb", "-D", "/tmp/pgdata", "-A", "trust", "--encoding=UTF8", "--no-locale")
    m.ejecutar("pg_ctl", "-D", "/tmp/pgdata", "-l", "/tmp/pg.log", "-o", "-c listen_addresses='' -k /tmp", "-w", "start")
    try:
        m.ejecutar("createdb", "ensayo")
        m.verificar_destino()
        m.ejecutar("pg_restore", "--single-transaction", "--exit-on-error", "--no-owner", "--no-acl",
                   "-d", "ensayo", datos=entrada.read())
        comprobar(set(medios))
        if "--publicacion" in sys.argv:
            ensayar_publicacion()
        print(json.dumps(m.INFORME))
    finally:
        m.ejecutar("pg_ctl", "-D", "/tmp/pgdata", "-m", "fast", "-w", "stop")


if __name__ == "__main__":
    try:
        restaurar()
    except Exception as error:
        import traceback
        print("Error de restauración", type(error).__name__, [(Path(f.filename).name, f.lineno)
              for f in traceback.extract_tb(error.__traceback__)[-4:]])
        sys.exit(1)
