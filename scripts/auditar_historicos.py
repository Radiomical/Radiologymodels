"""Diagnóstico local de 7.8.3.5. No publica, convierte ni guarda artículos."""
from collections import Counter, defaultdict
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess

import django


def probar_titulo(gestor, peticion, objeto, nombres):
    """Ensayar la edición de metadatos en memoria, incluso si el POST incluye HTML ajeno."""
    from django.db import transaction

    originales = [getattr(objeto, campo) for campo in nombres]
    titulo = objeto.title
    formulario = gestor.get_form(peticion, objeto, change=True, fields=["title"])
    datos = {campo: "<p>Texto que no debe guardarse</p>" for campo in nombres}
    datos["title"] = "Prueba de metadatos" if titulo != "Prueba de metadatos" else "Segundo título"
    with transaction.atomic():
        form = formulario(datos, instance=objeto)
        if set(form.fields) != {"title"} or not form.is_valid():
            raise RuntimeError("Revisar el formulario de título.")
        editado = form.save(commit=False)
        if [getattr(editado, campo) for campo in nombres] != originales:
            raise RuntimeError("El formulario procesó texto protegido.")
        # La lista explícita también evita pisar cambios simultáneos de otros campos.
        editado.save(update_fields=["title"])
        editado.refresh_from_db()
        if editado.title != datos["title"] or [getattr(editado, campo) for campo in nombres] != originales:
            raise RuntimeError("La edición del título alteró el artículo.")
        transaction.set_rollback(True)
    objeto.refresh_from_db()
    if objeto.title != titulo:
        raise RuntimeError("La prueba de metadatos no se revirtió.")


def inventario():
    """Separar campos declarados, formularios disponibles y valores que tienen contenido."""
    from ckeditor.fields import RichTextField
    from ckeditor.widgets import CKEditorWidget
    from django.apps import apps
    from django.contrib import admin
    from django.contrib.auth import get_user_model
    from django.test import RequestFactory

    peticion = RequestFactory().get("/")
    # Solo se construyen formularios. No hace falta autenticar ni guardar un usuario.
    peticion.user = get_user_model()(is_active=True, is_staff=True, is_superuser=True)
    resumen = defaultdict(Counter)
    muestras = []
    for modelo in apps.get_models():
        nombres = [f.name for f in modelo._meta.fields if isinstance(f, RichTextField)]
        if not nombres:
            continue
        etiqueta = modelo._meta.label
        fila = resumen[etiqueta]
        fila["campos"] = len(nombres)
        gestor = admin.site._registry.get(modelo)
        if gestor:
            campos = gestor.get_form(peticion).base_fields.values()
            fila["editores"] = sum(isinstance(c.widget, CKEditorWidget) for c in campos)
        # Conservar la agrupación por artículo sin enviar identificadores, títulos ni rutas de Admin.
        for objeto in modelo.objects.all().iterator():
            fila["registros"] += 1
            valores = [getattr(objeto, campo) for campo in nombres]
            contenidos = [v for v in valores if v and v.strip()]
            if contenidos:
                fila["valores"] += len(contenidos)
                muestras.append((etiqueta, contenidos))
            if gestor and "title" in {f.name for f in modelo._meta.fields}:
                probar_titulo(gestor, peticion, objeto, nombres)
                fila["titulosProbados"] += 1
    return resumen, muestras


def main():
    os.environ["DJANGO_SETTINGS_MODULE"] = "Webb.settings_test"
    django.setup()
    from django.conf import settings
    from django.db import connection

    raiz = Path(settings.BASE_DIR)
    origen = raiz / ".local/radiologymodels.sqlite3"
    inicial = hashlib.sha256(origen.read_bytes()).digest()
    connection.ensure_connection()
    db = connection.connection
    if connection.vendor != "sqlite" or db.execute("PRAGMA database_list").fetchall() != [(0, "main", "")]:
        raise RuntimeError("Solo se admite SQLite en memoria.")
    try:
        with closing(sqlite3.connect(origen.as_uri() + "?mode=ro", uri=True)) as fuente:
            fuente.backup(db)
        resumen, muestras = inventario()
        db.execute("PRAGMA query_only=ON")
        if not muestras:
            raise RuntimeError("Faltan muestras históricas para la comparación.")
        resultado = subprocess.run(["node", "scripts/auditar_historicos.cjs"], cwd=raiz,
                                   input=json.dumps([valores for _, valores in muestras]).encode(),
                                   stdout=subprocess.PIPE, check=True)
        filas = json.loads(resultado.stdout)
        if len(filas) != len(muestras):
            raise RuntimeError("Chrome no devolvió todos los resultados.")
        for (modelo, originales), fila in zip(muestras, filas):
            if fila["evaluados"] != len(originales):
                raise RuntimeError("Hay campos sin evaluar.")
            resumen[modelo].update(fila)
        # Devolver solo cifras agregadas. Una diferencia exige revisión, no implica pérdida por sí misma.
        total = Counter()
        for fila in resumen.values():
            total.update(fila)
        print(json.dumps({"modelos": resumen, "total": total}, indent=2))
    finally:
        connection.close()
        if hashlib.sha256(origen.read_bytes()).digest() != inicial:
            raise RuntimeError("El archivo SQLite cambió durante el ensayo.")


if __name__ == "__main__":
    main()
