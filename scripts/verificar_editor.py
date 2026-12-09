"""Comprobar el editor local sin guardar sesiones, borradores ni capturas en disco."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import subprocess

import django
from bs4 import BeautifulSoup


def main():
    os.environ["DJANGO_SETTINGS_MODULE"] = "Webb.settings_test"
    django.setup()
    from django.conf import settings
    from django.contrib import admin
    from django.db import connection
    from django.urls import reverse
    from FISICARM.forms import BloqueForm, EditorTiptap
    from FISICARM.models import BloqueContenido, Capitulo
    from FISICARM.transferencia.lector import exigir
    from FISICARM.transferencia.manifiesto import huella
    from scripts.verificar_transferencia import sesion_otp

    raiz = Path(settings.BASE_DIR)
    original = raiz / ".local/radiologymodels.sqlite3"
    inicial = huella(original.read_bytes())
    connection.ensure_connection()
    db = connection.connection
    exigir(connection.vendor == "sqlite" and db.execute("PRAGMA database_list").fetchall() == [(0, "main", "")],
           "Se requiere una base en memoria.")
    with closing(sqlite3.connect(original.as_uri() + "?mode=ro", uri=True)) as fuente:
        fuente.backup(db)

    # Enviar al navegador solo el texto de edición. El MathML permanece en el servidor.
    campos, formularios = [], []
    for bloque in BloqueContenido.objects.select_related("capitulo", "experimento"):
        form = BloqueForm(bloque=bloque, posicion=1, total=1)
        campo = form.fields.get("contenido")
        if campo and isinstance(campo.widget, EditorTiptap):
            campos.append((bloque.tipo, campo.initial))
            formularios.append(form)
    exigir(campos, "No se encontró ningún bloque para Tiptap.")
    from scripts.verificar_tc import revisar_alta, revisar_historicos
    cliente = sesion_otp()
    campos_tc = revisar_historicos(cliente)
    formula = "<math><msub><mi>T</mi><mn>1</mn></msub></math>"
    ejemplos = {"texto": f"<p>Señal {formula}</p>", "epigrafe": "<h2>Relajación</h2>",
                "tabla": "<table><tbody><tr><td><p>Tiempo</p></td></tr></tbody></table>",
                "bibliografia": "<p>Referencia</p>"}
    paginas, bloques = {}, {}
    for tipo, html in ejemplos.items():
        cap = Capitulo.objects.create(titulo="Prueba de edición", slug="ensayo-editor-" + tipo)
        bloque = cap.bloques.create(orden=10, tipo=tipo, contenido=html)
        url = reverse("admin:fisicarm_editar", args=[cap.pk, bloque.uuid])
        bloques[tipo] = cap, bloque, url
        paginas[tipo] = cliente.get(url).content.decode()
    for tipo in ("texto", "epigrafe", "tabla"):
        cap = Capitulo.objects.create(titulo="Alta de prueba", slug="alta-editor-" + tipo)
        url = reverse("admin:fisicarm_nuevo", args=[cap.pk, tipo])
        bloques["alta-" + tipo] = cap, None, url
        paginas["alta-" + tipo] = cliente.get(url).content.decode()
    from TC.models import fisicatc
    ejemplo = fisicatc.objects.create(
        title="Prueba de comparación", title2="Fundamentos", title3="Referencias",
        contenido2='<h3>Ejemplo</h3><p style="margin-left:40px"><span style="color:#2980b9">Texto de prueba</span></p>',
        contenido3='<p><a href="https://example.org/">Referencia de ejemplo</a></p>')
    paginas["comparar"] = cliente.get(reverse("admin:tc_revisar_conversion", args=[ejemplo.pk])).content.decode()
    paginas["tc"] = cliente.get(reverse("admin:TC_fisicatc_add")).content.decode()
    ruta = reverse("admin:jsi18n")
    traducciones = {"ruta": ruta, "js": cliente.get(ruta).content.decode()}
    datos = dict(camposTC=campos_tc, traducciones=traducciones, campos=campos, paginas=paginas, admin=str(Path(admin.__file__).parent / "static"))
    proceso = subprocess.run(["node", "scripts/verificar_editor.cjs"], cwd=raiz,
                             input=json.dumps(datos).encode(), stdout=subprocess.PIPE, check=True)
    resultado = json.loads(proceso.stdout)
    print("Bloques revisados:", len(campos), "con código de respaldo:", resultado["respaldo"])
    exigir(not resultado["respaldo"] and len(resultado["editados"]) == len(campos),
           "Hay bloques que requieren revisión manual.")
    for form, html in zip(formularios, resultado["editados"]):
        form.cleaned_data = {"contenido": html}
        limpio = form.clean_contenido()
        exigir(all(xml in limpio for xml in form.formulas.values()), "Se perdió una fórmula.")
    print("Ediciones validadas:", len(formularios), "Capturas sintéticas:", resultado["salida"])
    for tipo, (cap, bloque, url) in bloques.items():
        enviado = resultado["formularios"][tipo]
        exigir(cliente.post(url, enviado).status_code == 302, f"Django rechazó la edición de {tipo}.")
        if bloque is None:
            bloque = cap.bloques.get()
            url = reverse("admin:fisicarm_editar", args=[cap.pk, bloque.uuid])
        else:
            bloque.refresh_from_db()
        esperado = enviado["contenido"].replace("[[F1]]", formula)
        exigir(bloque.contenido == esperado and bloque.contenido != ejemplos.get(tipo), f"Guardado incorrecto en {tipo}.")
        pagina = BeautifulSoup(cliente.get(url).content, "html.parser")
        # HTML descarta el primer salto de línea de textarea. El parser de Python lo conserva.
        texto = pagina.select_one("textarea[data-tiptap]").text.removeprefix("\n")
        exigir(texto == enviado["contenido"], "Error al reabrir el bloque.")
    revisar_alta(cliente, resultado["formularios"]["tc"])
    connection.close()
    exigir(huella(original.read_bytes()) == inicial, "La SQLite editorial ha cambiado.")
    print("Alta, edición y reapertura correctas con OTP. SQLite original intacta.")


if __name__ == "__main__":
    main()
