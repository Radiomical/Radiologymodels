"""Ensayo 7.2 con Docker Desktop local. No acepta una URL ni una base de producción."""

import argparse
import logging
import multiprocessing
import os
import re
import secrets
import sqlite3
import subprocess
import time
from contextlib import closing, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import django


def docker(*args, **opciones):
    """Fijar el contexto local y no heredar una dirección de Docker remota."""
    entorno = os.environ.copy()
    for clave in ("DOCKER_HOST", "DOCKER_CONTEXT"):
        entorno.pop(clave, None)
    entorno.update(opciones.pop("variables", {}))
    return subprocess.run(["docker", "--context", "desktop-linux", *args], env=entorno,
                          check=True, text=True, stdout=subprocess.PIPE, **opciones).stdout.strip()


@contextmanager
def servidor(version):
    """Puerto aleatorio de loopback, datos en memoria y contraseña de un solo ensayo."""
    endpoint = docker("context", "inspect", "desktop-linux", "--format", "{{.Endpoints.docker.Host}}")
    if endpoint != "npipe:////./pipe/dockerDesktopLinuxEngine":
        raise RuntimeError("Se requiere el contexto local de Docker Desktop para Windows.")
    clave = secrets.token_urlsafe(32)
    nombre = "ensayo_rm_" + secrets.token_hex(6)
    # La imagen oficial cambió la raíz del volumen en PostgreSQL 18.
    # En ambos casos los datos deben quedar dentro de la memoria del contenedor.
    volumen = "/var/lib/postgresql" if version == "18.6" else "/var/lib/postgresql/data"
    contenedor = docker(
        "run", "--rm", "-d", "--name", nombre, "-p", "127.0.0.1::5432",
        "--tmpfs", f"{volumen}:rw,size=512m",
        "-e", "POSTGRES_PASSWORD", "-e", "POSTGRES_DB=" + nombre,
        "-e", "POSTGRES_USER=ensayo", f"postgres:{version}-bookworm",
        variables={"POSTGRES_PASSWORD": clave},
    )
    try:
        puerto = docker("port", contenedor, "5432/tcp").removeprefix("127.0.0.1:")
        for _ in range(60):
            try:
                # El proceso temporal de initdb solo utiliza el socket interno.
                docker("exec", contenedor, "pg_isready", "-h", "127.0.0.1", "-U", "ensayo", "-d", nombre)
                break
            except subprocess.CalledProcessError:
                time.sleep(1)
        else:
            raise RuntimeError("El servidor desechable no está disponible.")
        yield {"ENGINE": "django.db.backends.postgresql", "NAME": nombre, "USER": "ensayo",
               "PASSWORD": clave, "HOST": "127.0.0.1", "PORT": int(puerto),
               "OPTIONS": {"connect_timeout": 5}}
    finally:
        docker("stop", "--time", "10", contenedor)
        print("Contenedor temporal detenido y retirado.")


def comprobar_estaticos(temporal):
    from django.conf import settings
    from django.core.management import call_command
    from FISICARM.modulos import MODULOS, resolver
    from FISICARM.transferencia.lector import exigir
    from scripts.verificar_transferencia import inventario

    raiz = Path(settings.STATIC_ROOT)
    exigir(raiz == temporal / "recogidos", "Destino de estáticos inesperado.")
    call_command("collectstatic", verbosity=0, interactive=False)
    fuentes = inventario(settings.BASE_DIR / "static" / "fisicarm")
    exigir(fuentes and inventario(raiz / "fisicarm") == fuentes, "Estáticos incompletos o alterados.")
    for clave in MODULOS:
        modulo = resolver(clave)
        exigir(modulo, f"No se puede resolver el módulo {clave}.")
        declarados = {raiz / ruta for ruta in (modulo.script, modulo.calculo, *modulo.recursos)}
        exigir(all(p.is_file() for p in declarados), f"Falta un recurso de {clave}.")
        # Recorrer los import relativos del módulo de interfaz hasta sus cálculos.
        pendientes, visitados = [raiz / modulo.script], set()
        while pendientes:
            archivo = pendientes.pop()
            if archivo in visitados:
                continue
            visitados.add(archivo)
            exigir(archivo in declarados, f"Dependencia sin declarar en {clave}: {archivo.name}")
            for ruta in re.findall(r'''\bfrom\s+["']([^"']+)["']''', archivo.read_text("utf-8")):
                pendientes.append((archivo.parent / ruta).resolve())
        exigir(raiz / modulo.calculo in visitados, f"Cálculo desconectado en {clave}.")
    print(f"Estáticos: {len(fuentes)} archivos idénticos y {len(MODULOS)} módulos resueltos.")


def comprobar_bloqueo(paquete, codigo):
    """Una segunda conexión mantiene abierta una escritura que el importador no debe pisar."""
    from django.db import OperationalError, connection
    from FISICARM.transferencia.aplicacion import aplicar
    from FISICARM.transferencia.lector import exigir

    with closing(connection.copy()) as otro:
        otro.set_autocommit(False)
        try:
            with otro.cursor() as cursor:
                cursor.execute('LOCK TABLE "FISICARM_capitulo" IN ROW EXCLUSIVE MODE')
                try:
                    aplicar(paquete, codigo)
                except OperationalError as error:
                    exigir(error.__cause__.pgcode == "55P03", "Error de bloqueo inesperado.")
                else:
                    raise RuntimeError("La escritura concurrente no impidió aplicar.")
        finally:
            otro.rollback()
    print("Concurrencia: NOWAIT detectó el bloqueo (55P03).")


def destino(configuracion, temporal, paquete, originales):
    """Proceso aparte para no intercambiar conexiones entre el origen y el destino."""
    from Webb import settings_test
    settings_test.DATABASES = {"default": configuracion}
    settings_test.STATIC_ROOT = temporal / "recogidos"
    django.setup()
    from django.core.files.storage import FileSystemStorage
    from django.core.management import call_command
    from django.db import connection
    from FISICARM.models import BaseTransferencia, BloqueContenido, Capitulo
    from FISICARM.transferencia.aplicacion import aplicar
    from FISICARM.transferencia.exportador import exportar
    from FISICARM.transferencia.lector import cargar, exigir
    from FISICARM.transferencia.simulacion import revisar
    from RM.models import fisicarm
    from scripts.verificar_transferencia import inventario, otras_tablas, vistas

    logging.getLogger("django.request").setLevel(logging.ERROR)
    with connection.cursor() as cursor:
        cursor.execute("SELECT current_database(), current_user, current_setting('server_version')")
        nombre, usuario, version = cursor.fetchone()
        exigir(nombre == configuracion["NAME"] and nombre.startswith("ensayo_rm_") and usuario == "ensayo",
               "El servidor no es el destino privado de este ensayo.")
        print("PostgreSQL", version)
    call_command("migrate", interactive=False, verbosity=0)
    call_command("migrate", check_unapplied=True, interactive=False, verbosity=0)
    comprobar_estaticos(temporal)
    fisicarm.objects.create(title="Entrada histórica de ensayo")
    externas = otras_tablas()
    campo = BloqueContenido._meta.get_field("imagen")
    with patch.object(campo, "storage", FileSystemStorage(temporal / "privado")), \
            patch("FISICARM.transferencia.aplicacion.carpeta_privada", return_value=temporal), \
            patch("FISICARM.transferencia.exportador.carpeta_privada", return_value=temporal):
        datos = cargar(paquete)
        primera = revisar(datos)
        exigir(not primera.conflictos, "Hay conflictos en el destino de ensayo.")
        comprobar_bloqueo(paquete, primera.codigo)
        exigir(not Capitulo.objects.exists() and not BaseTransferencia.objects.exists(),
               "El intento bloqueado dejó registros.")
        respaldo = aplicar(paquete, primera.codigo)
        exigir(respaldo and (respaldo / "operacion.json").is_file(), "Falta el respaldo.")
        segunda = revisar(datos)
        exigir(segunda.base_completa and not segunda.conflictos and not any(segunda.pendientes.values()),
               "El destino difiere del paquete.")
        estado = inventario(temporal / "privado"), set(temporal.iterdir())
        exigir(aplicar(paquete, segunda.codigo) is None, "La segunda aplicación no fue neutra.")
        exigir(revisar(datos).codigo == segunda.codigo and estado == (
            inventario(temporal / "privado"), set(temporal.iterdir())), "Cambió el destino.")
        exigir(otras_tablas() == externas, "Cambió otra aplicación.")
        copia, _ = exportar(list(Capitulo.objects.values_list("pk", flat=True)))
        exigir(cargar(copia) == datos, "El ZIP reexportado difiere del original.")
        exigir(vistas() == originales, "Las vistas OTP o sus imágenes han cambiado.")
        print(f"Transferencia: {BaseTransferencia.objects.count()} huellas, {len(externas)} tablas externas intactas.")
        print("Segunda aplicación neutra. ZIP, vistas e imágenes coincidentes.")
    # Django crea su propia base test_… dentro del mismo contenedor temporal.
    call_command("test", interactive=False, verbosity=1)
    connection.close()


def main():
    opciones = argparse.ArgumentParser(description=__doc__)
    opciones.add_argument("--version-pg", choices=("16", "18.6"), default="16")
    argumentos = opciones.parse_args()
    os.environ["DJANGO_SETTINGS_MODULE"] = "Webb.settings_test"
    django.setup()
    from django.conf import settings
    from django.db import connection
    from FISICARM.models import Capitulo
    from FISICARM.transferencia.exportador import exportar
    from FISICARM.transferencia.lector import exigir
    from FISICARM.transferencia.manifiesto import huella
    from scripts.verificar_transferencia import inventario, vistas

    logging.getLogger("django.request").setLevel(logging.ERROR)
    connection.ensure_connection()
    db = connection.connection
    exigir(connection.vendor == "sqlite" and db.execute("PRAGMA database_list").fetchall() == [(0, "main", "")],
           "Se requiere SQLite en memoria para el origen.")
    origen = settings.BASE_DIR / ".local" / "radiologymodels.sqlite3"
    medios = settings.BASE_DIR / "MediaPrivada"
    inicial = huella(origen.read_bytes()), inventario(medios)
    with closing(sqlite3.connect(origen.as_uri() + "?mode=ro", uri=True)) as fuente:
        fuente.backup(db)
    with TemporaryDirectory() as carpeta:
        temporal = Path(carpeta)
        with patch("FISICARM.transferencia.exportador.carpeta_privada", return_value=temporal):
            paquete, _ = exportar(list(Capitulo.objects.values_list("pk", flat=True)))
        originales = vistas()
        with servidor(argumentos.version_pg) as configuracion:
            proceso = multiprocessing.get_context("spawn").Process(
                target=destino, args=(configuracion, temporal, paquete, originales))
            proceso.start()
            proceso.join()
            exigir(proceso.exitcode == 0, "Falló el proceso aislado de PostgreSQL.")
    exigir(inicial == (huella(origen.read_bytes()), inventario(medios)), "El origen ha cambiado.")
    print("OK. Origen intacto.")


if __name__ == "__main__":
    main()
