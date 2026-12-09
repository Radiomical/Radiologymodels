"""Evaluación 7.8.3.5.5. Formularios temporales, SQLite en memoria y resultados agregados."""
from collections import Counter
from contextlib import closing, contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import subprocess
from unittest.mock import patch

import django
from bs4 import BeautifulSoup


@contextmanager
def prototipo(gestor, nombres):
    """Sustituir solo en este proceso los campos de texto del Admin real de cada modelo."""
    from django import forms
    from FISICARM.forms import EditorTiptap
    from TC.forms import validar_texto_tc

    original = gestor.formfield_for_dbfield

    class TextoEnsayo(forms.CharField):
        def clean(self, value):
            return validar_texto_tc(super().clean(value) or "")

    def construir(campo, request, **kwargs):
        if campo.name in nombres:
            return TextoEnsayo(label=campo.verbose_name, required=not campo.blank,
                               widget=EditorTiptap(attrs={"data-tiptap": "tc"}))
        return original(campo, request, **kwargs)

    with patch.object(gestor, "formfield_for_dbfield", construir):
        yield


def alta(cliente, modelo, nombres, enviados=None):
    """Renderizar los campos, después enviar la edición de Chrome y comprobar la reapertura."""
    from django.contrib import admin
    from django.db import transaction
    from django.urls import reverse
    from FISICARM.transferencia.lector import exigir

    meta = modelo._meta
    prefijo = f"admin:{meta.app_label}_{meta.model_name}_"
    url = reverse(prefijo + "add")
    with prototipo(admin.site._registry[modelo], nombres), transaction.atomic():
        if enviados is None:
            respuesta = cliente.get(url)
            exigir(respuesta.status_code == 200, f"No se pudo abrir {meta.label}.")
            pagina = BeautifulSoup(respuesta.content, "html.parser")
            textos = pagina.select("textarea[data-tiptap]")
            exigir({t["name"] for t in textos} == set(nombres), f"Campos ausentes en {meta.label}.")
            exigir("ckeditor.js" not in str(pagina).lower(), f"Editor duplicado en {meta.label}.")
            # No enviar al navegador opciones de relaciones ni datos de sesión.
            for t in textos:
                t.clear()
            return "".join(map(str, textos))

        datos = {"title": "Ensayo temporal " + meta.label, "subtitulo": "Prueba",
                 "published_0": "2026-12-09", "published_1": "12:00:00",
                 "autor": "Prueba", "explicaautor": "Ensayo", "bibliografia": "Referencia",
                 "description": "Descripción de ejemplo", "modalidad_imagen": "ecografia", "title2": "A", "title3": "B", **enviados}
        for i in range(1, 7):
            datos[f"datosimagen{i}"] = f"Imagen {i}"
        for i, valor in enumerate(enviados.values(), 1):
            exigir(valor == f"<p>Campo <strong>{i}</strong></p>", "Los editores se han cruzado.")
        respuesta = cliente.post(url, datos)
        if respuesta.status_code != 302:
            errores = BeautifulSoup(respuesta.content, "html.parser").select(".errors [name]")
            raise RuntimeError(f"Alta rechazada en {meta.label}: {[e['name'] for e in errores]}")
        obj = modelo.objects.get(title=datos["title"])
        cambio = reverse(prefijo + "change", args=[obj.pk])
        pagina = BeautifulSoup(cliente.get(cambio).content, "html.parser")
        for nombre in nombres:
            campo = pagina.select_one(f"textarea[data-tiptap][name={nombre}]")
            exigir(campo and campo.text.strip() == getattr(obj, nombre) == enviados[nombre],
                   f"Reapertura incorrecta en {meta.label}.")
        transaction.set_rollback(True)


def firma(arbol):
    """Los saltos entre bloques pueden desaparecer del HTML sin unir palabras al leer."""
    for bloque in arbol.select("p, h3, h4, li, br, th, td"):
        bloque.insert_before(" ")
        bloque.insert_after(" ")
    return " ".join(arbol.get_text().split()), [a["href"] for a in arbol.select("a[href]")]


def examinar(obj, nombres, fila, propuestas):
    """Clasificar el registro completo. Ningún campo omitido cuenta como convertido."""
    from django.core.exceptions import ValidationError
    from django.db.models import FileField
    from TC.conversion import adaptar, MAX_ARCHIVOS

    fila["entradas"] += 1
    incidencias = set()
    indices, textos = [], {}
    for nombre in nombres:
        html = getattr(obj, nombre)
        if not html or not html.strip():
            continue
        fila["textos"] += 1
        fuente = BeautifulSoup(html, "html.parser")
        if fuente.find("img"):
            incidencias.add("incrustadas")
        try:
            _, salida, avisos = adaptar(html)
        except ValidationError:
            incidencias.add("formato")
            continue
        destino = BeautifulSoup(salida, "html.parser")
        if firma(fuente) != firma(destino):
            incidencias.add("diferencias")
            continue
        if avisos:
            incidencias.add("avisos")
        indices.append(len(propuestas))
        propuestas.append(salida)
        textos[nombre] = salida

    total = 0
    for campo in obj._meta.fields:
        if isinstance(campo, FileField) and (archivo := getattr(obj, campo.name)):
            fila["archivos"] += 1
            if campo.name not in ("imagen1", "imagen2", "imagen3", "imagen4", "video"):
                incidencias.add("adicionales")
            try:
                total += archivo.size
            except (OSError, ValueError):
                incidencias.add("ausentes")
    if total > MAX_ARCHIVOS:
        incidencias.add("grandes")
    if any(getattr(obj, campo.name).exists() for campo in obj._meta.many_to_many):
        incidencias.add("relaciones")
    fila.update(incidencias)
    return obj, indices, textos, incidencias


def ensayar_fila(obj, indices, textos, incidencias, estados, fila):
    """Simular ida y vuelta mediante UPDATE limitado al texto, sin invocar guardados de archivos."""
    from django.db import transaction
    from FISICARM.transferencia.lector import exigir
    from TC.conversion import campos, huella

    fallos = {estados[i] for i in indices} - {"visual"}
    fila["visuales"] += sum(estados[i] == "visual" for i in indices)
    if fallos:
        fila.update(fallos)
        return
    if not textos or incidencias & {"formato", "diferencias", "incrustadas"}:
        return
    anteriores = campos(obj)
    consulta = type(obj).objects.filter(pk=obj.pk)
    with transaction.atomic():
        consulta.update(**textos)
        exigir(campos(consulta.get()) == {**anteriores, **textos}, "Cambios adicionales al adaptar.")
        consulta.update(**{n: anteriores[n] for n in textos})
        exigir(huella(campos(consulta.get())) == huella(anteriores), "Falló la recuperación exacta.")
        transaction.set_rollback(True)
    fila["compatibles"] += 1
    if "avisos" not in incidencias:
        fila["sin_avisos"] += 1
    if not incidencias & {"grandes", "ausentes", "adicionales", "relaciones"}:
        fila["con_recursos"] += 1


def evaluar(raiz):
    from ckeditor.fields import RichTextField
    from django.apps import apps
    from django.contrib import admin
    from django.db.models import FileField
    from scripts.verificar_transferencia import sesion_otp, otras_tablas
    from FISICARM.transferencia.lector import exigir

    cliente = sesion_otp()
    previo = otras_tablas()
    resumen, formularios, propuestas, entradas, altas = {}, [], [], [], []
    for modelo in apps.get_models():
        meta = modelo._meta
        nombres = [f.name for f in meta.fields if isinstance(f, RichTextField)]
        if not nombres:
            continue
        fila = resumen[meta.label] = Counter(campos=len(nombres), admin=int(modelo in admin.site._registry),
                                             ficheros=sum(isinstance(f, FileField) for f in meta.fields),
                                             grupos=len(meta.many_to_many))
        if fila["admin"]:
            formularios.append(alta(cliente, modelo, nombres))
            altas.append((modelo, nombres))
        for obj in modelo.objects.all().iterator():
            entradas.append((fila, examinar(obj, nombres, fila, propuestas)))

    datos = json.dumps(dict(formularios=formularios, propuestas=propuestas)).encode()
    proceso = subprocess.run(["node", "scripts/evaluar_editores.cjs"], cwd=raiz, input=datos,
                             stdout=subprocess.PIPE, check=True)
    salida = json.loads(proceso.stdout)
    exigir(len(salida["altas"]) == len(altas) and len(salida["estados"]) == len(propuestas),
           "La evaluación de Chrome quedó incompleta.")
    for (modelo, nombres), valores in zip(altas, salida["altas"]):
        alta(cliente, modelo, nombres, valores)
        resumen[modelo._meta.label]["probados"] = len(nombres)
    for fila, muestra in entradas:
        ensayar_fila(*muestra, salida["estados"], fila)
    exigir(otras_tablas() == previo, "La prueba dejó cambios en la copia.")
    return resumen


def informe(raiz, resumen, total):
    """Generar una página local sin identificadores, enlaces ni textos de los artículos."""
    from django.template import Context, Template
    from django.utils.timezone import localdate

    etiquetas = {"formato": "formato rechazado", "incrustadas": "con imagen incrustada",
                 "respaldo": "requieren código", "edicion": "fallo al editar",
                 "diferencias": "cambio de texto o enlace", "grandes": "superan 16 MiB",
                 "adicionales": "con otros archivos", "ausentes": "con archivo ausente",
                 "relaciones": "con relaciones", "avisos": "con avisos de estilo o estructura"}
    filas = []
    for nombre, datos in sorted(resumen.items(), key=lambda par: par[0].lower()):
        notas = [f"{datos[k]} {texto}" for k, texto in etiquetas.items() if datos[k]]
        if not datos["entradas"]:
            notas.append("Sin muestras históricas")
        filas.append((nombre, datos, " · ".join(notas) or "Sin incidencias detectadas"))
    plantilla = Template(Path(__file__).with_name("informe_editores.html").read_text(encoding="utf8"))
    html = plantilla.render(Context({"filas": filas, "total": total, "fecha": localdate().isoformat(),
                                    "apps": sorted({k.split(".")[0] for k in resumen})}))
    (raiz / ".local/compatibilidad-tiptap.html").write_text(html, encoding="utf8")


def main():
    os.environ["DJANGO_SETTINGS_MODULE"] = "Webb.settings_test"
    django.setup()
    from django.conf import settings
    from django.db import connection
    from FISICARM.transferencia.lector import exigir

    raiz = Path(settings.BASE_DIR)
    origen = raiz / ".local/radiologymodels.sqlite3"
    inicial = sha256(origen.read_bytes()).digest()
    connection.ensure_connection()
    db = connection.connection
    exigir(connection.vendor == "sqlite" and db.execute("PRAGMA database_list").fetchall() == [(0, "main", "")],
           "Se requiere una base en memoria.")
    try:
        with closing(sqlite3.connect(origen.as_uri() + "?mode=ro", uri=True)) as fuente:
            fuente.backup(db)
        resumen = evaluar(raiz)
    finally:
        connection.close()
        exigir(sha256(origen.read_bytes()).digest() == inicial, "La SQLite editorial ha cambiado.")
    total = Counter()
    for fila in resumen.values():
        total.update(fila)
    informe(raiz, resumen, total)
    print(json.dumps({"total": total, "modelos": resumen}, indent=2))


if __name__ == "__main__":
    main()
