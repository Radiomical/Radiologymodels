"""Comprobar el editor y poblar solo la base nueva de esta sesión."""
from pathlib import Path
import secrets

import django
from django.conf import settings
from django.core.management import call_command
from django.db import connection
from django.test import Client
from django.urls import reverse
from django_otp.oath import totp
from PIL import Image


def exigir(condicion, mensaje):
    if not condicion:
        raise RuntimeError(mensaje)


def preparar():
    django.setup()
    archivo = Path(__file__).resolve().with_name("ensayo.sqlite3")
    exigir(connection.vendor == "sqlite" and connection.settings_dict["NAME"] == archivo
           and not archivo.exists() and not archivo.is_symlink(), "Base temporal incorrecta.")
    call_command("check")
    call_command("migrate", interactive=False, verbosity=0)
    call_command("migrate", check_unapplied=True, interactive=False, verbosity=0)
    call_command("collectstatic", interactive=False, verbosity=0)

    from AVANCE.models import Escrito_Pensamiento
    from FISICARM.models import Capitulo, Experimento
    from FISICARM.modulos import MODULOS, resolver
    from django.contrib.auth import get_user_model
    from django_otp.plugins.otp_totp.models import TOTPDevice

    settings.MEDIA_ROOT.mkdir()
    Image.new("RGB", (20, 20), "navy").save(settings.MEDIA_ROOT / "ensayo.png")
    Escrito_Pensamiento.objects.create(title="Entrada de ensayo", imagen="ensayo.png")
    for clave, modulo in MODULOS.items():
        exigir(resolver(clave), f"Faltan recursos para {clave}")
        Experimento.objects.update_or_create(
            modulo=clave, defaults=dict(nombre=modulo.nombre, slug=clave, publicado=True))
    cap = Capitulo.objects.create(titulo="Demostración privada de Física RM", slug="ensayo")
    bloque = cap.bloques.create(orden=10, tipo="texto", contenido="<p>Inicial</p>")
    cliente = Client()
    clave = secrets.token_urlsafe()
    usuario = get_user_model().objects.create_superuser(username=secrets.token_hex(12), password=clave)
    dispositivo = TOTPDevice.objects.create(user=usuario, name="Temporal")
    ruta = reverse("admin:fisicarm_editar", args=[cap.pk, bloque.uuid])
    datos = dict(username=usuario.username, password=clave, next=ruta)
    login = reverse("admin:login")
    exigir(cliente.post(login, datos).status_code == 200 and cliente.get(ruta).status_code == 302,
           "Se debe exigir el segundo factor.")
    datos.update(otp_device=dispositivo.persistent_id, otp_token=str(totp(dispositivo.bin_key)).zfill(6))
    exigir(cliente.post(login, datos).status_code == 302 and b"data-tiptap" in cliente.get(ruta).content,
           "Revisar el acceso con OTP o la carga del editor.")
    texto = "<p>Esta prueba utiliza datos sintéticos. Explora los simuladores en el laboratorio.</p>"
    respuesta = cliente.post(ruta, dict(version=cap.actualizado.isoformat(), posicion=1, contenido=texto))
    bloque.refresh_from_db()
    exigir(respuesta.status_code == 302 and bloque.contenido == texto, "Revisar la edición.")
    cap.refresh_from_db()
    cap.estado = cap.Estado.PUBLICADO
    cap.save()
    usuario.delete()
    connection.close()
    Path(__file__).with_name("modulos.txt").write_text("\n".join(MODULOS))
    print("OTP y edición verificados en SQLite temporal.", len(MODULOS), "simuladores.")


if __name__ == "__main__":
    preparar()
