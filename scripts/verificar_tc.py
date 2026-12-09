"""Ensayar la migración y el Admin de TC sobre la copia en memoria del verificador."""
from hashlib import sha256

from bs4 import BeautifulSoup
from django.core.management import call_command
from django.db import connection, transaction
from django.urls import reverse

from FISICARM.transferencia.lector import exigir
from TC.forms import METADATOS, TEXTOS
from TC.models import fisicatc


def huellas():
    """Distinguir un campo nulo de una cadena vacía y respetar los saltos de línea."""
    return {pk: tuple(sha256(t.encode()).digest() if t is not None else None for t in textos)
            for pk, *textos in fisicatc.objects.values_list("pk", *TEXTOS)}


def revisar_historicos(cliente):
    exigir(connection.vendor == "sqlite" and connection.connection.execute(
        "PRAGMA database_list").fetchall()[0] == (0, "main", ""), "Se necesita la copia en memoria.")
    antes = huellas()
    call_command("migrate", "TC", verbosity=0, interactive=False)
    exigir(antes == huellas(), "La migración alteró los textos.")
    campos_tc = []
    registros = valores = 0
    for obj in fisicatc.objects.exclude(editor_origen="tiptap"):
        url = reverse("admin:TC_fisicatc_change", args=[obj.pk])
        pagina = cliente.get(url)
        exigir(pagina.status_code == 200 and b"tiptap.min.js" not in pagina.content
               and b"ckeditor.js" not in pagina.content, "Editor activo en una entrada protegida.")
        datos = {k: getattr(obj, k) or "" for k in METADATOS}
        version = BeautifulSoup(pagina.content, "html.parser").select_one("[name=version_tc]")["value"]
        datos.update(version_tc=version, title="Ensayo de conservación", contenido2="Cambio", contenido3="Cambio",
                     editor_origen="tiptap")
        with transaction.atomic():
            respuesta = cliente.post(url, datos)
            exigir(respuesta.status_code == 302, "Falló la edición histórica.")
            obj.refresh_from_db()
            exigir(obj.title == datos["title"] and obj.editor_origen != "tiptap"
                   and antes == huellas(), "Se alteró el contenido protegido.")
            transaction.set_rollback(True)
        # No convertir ni enviar al navegador las entradas reales. Ensayar el ciclo
        # en la transacción de la copia y enviar solo el HTML adaptado a Chrome.
        if obj.editor_origen == "historico":
            with transaction.atomic():
                revision = reverse("admin:tc_revisar_conversion", args=[obj.pk])
                for origen in ("tiptap", "historico"):
                    previa = cliente.get(revision)
                    exigir(previa.status_code == 200, "Revisión bloqueada. Comprobar la compatibilidad.")
                    firma = BeautifulSoup(previa.content, "html.parser").select_one("[name=revision]")["value"]
                    respuesta = cliente.post(revision, {"revision": firma, "confirmar": "si"})
                    obj.refresh_from_db()
                    exigir(respuesta.status_code == 302 and obj.editor_origen == origen, "Error de conversión.")
                    if origen == "tiptap":
                        campos_tc.extend(getattr(obj, k) for k in TEXTOS if getattr(obj, k))
                exigir(antes == huellas(), "Restauración no idéntica.")
                transaction.set_rollback(True)
        registros += 1
        valores += sum(bool(getattr(obj, k)) for k in TEXTOS)
    print("TC. Entradas protegidas y valores con contenido verificados:", registros, valores)
    return campos_tc


def revisar_alta(cliente, datos):
    respuesta = cliente.post(reverse("admin:TC_fisicatc_add"), datos)
    exigir(respuesta.status_code == 302, "Falló el alta desde Chrome.")
    obj = fisicatc.objects.get(title=datos["title"], editor_origen="tiptap")
    url = reverse("admin:TC_fisicatc_change", args=[obj.pk])
    pagina = BeautifulSoup(cliente.get(url).content, "html.parser")
    publica = cliente.get(reverse("TC:fisicatc", args=[obj.pk])).content.decode()
    from TC.forms import validar_texto_tc
    for nombre in TEXTOS:
        esperado = validar_texto_tc(datos[nombre])
        campo = pagina.select_one(f"textarea[data-tiptap][name={nombre}]")
        exigir(campo.text.strip() == esperado and esperado in publica,
               "El texto de TC no coincide al reabrir o leer.")
    print("TC. Alta, reapertura y lectura pública correctas.")
