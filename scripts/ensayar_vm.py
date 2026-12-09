"""Windows · Transferir el paquete revisado y mantener abierta la vista privada de 8.6."""
import argparse
import hashlib
from http.client import HTTPConnection
from pathlib import Path
import re
import shlex
import subprocess
import sys
from threading import Thread

SCRIPTS = Path(__file__).resolve().parent
HUELLA = "033ad8b4f3ab73d77e92085c84b17422fc57d11184c2fcadc7f359ff401ff5dc"


def cargar():
    """Solo se admite el ZIP exacto probado en 8.5.4, aunque haya varios en .local."""
    for ruta in (SCRIPTS.parent / ".local").glob("candidato854-*/codigo.zip"):
        datos = ruta.read_bytes()
        if hashlib.sha256(datos).hexdigest() == HUELLA:
            return datos
    raise RuntimeError("No se encuentra el paquete verificado de 8.5.4. No se ha conectado.")


def programa(tamano):
    carpeta = SCRIPTS / "produccion"
    fuentes = {n: (carpeta / n).read_text(encoding="utf-8") for n in ("ajustes_previa.py", "datos_previa.py")}
    supervisor = (carpeta / "previa.py").read_text(encoding="utf-8")
    # Leer longitudes exactas deja libre la misma entrada SSH para solicitar el cierre.
    return (supervisor + f"\nmain(sys.stdin.buffer.read({tamano}), {HUELLA!r}, {fuentes!r})\n").encode()


def verificar_tunel():
    for ruta in ("/", "/fisica-rm/", "/fisica-rm/laboratorio/", "/static/radiologymodels-v1.js"):
        cliente = HTTPConnection("127.0.0.1", 8765, timeout=15)
        try:
            cliente.request("GET", ruta)
            r = cliente.getresponse()
            if r.status != 200 or r.getheader("X-RM-Version") != "nueva" or not r.read():
                raise RuntimeError("Respuesta inesperada en el túnel.")
        finally:
            cliente.close()


def cerrar_tunel(ssh):
    """El navegador puede dejar un canal medio abierto tras el cierre remoto."""
    try:
        ssh.wait(timeout=3)
    except subprocess.TimeoutExpired:
        # Solo el cliente que lanzó este programa, tras confirmar el retorno remoto.
        ssh.terminate()
        ssh.wait(timeout=5)


def esperar_intro(ssh):
    """Mantener la lectura de la salida activa incluso si vence el plazo remoto."""
    import msvcrt
    while msvcrt.getwch() != "\r":
        pass
    try:
        ssh.stdin.write(b"\n")
        ssh.stdin.flush()
    except (OSError, ValueError):
        # Si venció el tiempo máximo, el supervisor ya cerró su extremo.
        return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino")
    destino = parser.parse_args().destino
    if not re.fullmatch(r"[a-z_][a-z0-9_-]*@[a-zA-Z0-9.-]+", destino):
        raise RuntimeError("Se esperaba usuario@servidor.")
    datos = cargar()
    codigo = programa(len(datos))
    usuario = destino.split("@")[0]
    remoto = "cd ~/webpage_nueva && exec entorno/bin/python -I -B -u -c " + shlex.quote(
        f"import sys; exec(compile(sys.stdin.buffer.read({len(codigo)}), 'previa.py', 'exec'))")
    orden = ["ssh", "-T", "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
             "-o", "ForwardAgent=no", "-o", "ExitOnForwardFailure=yes", "-o", "ServerAliveInterval=20",
             "-o", "ConnectTimeout=20", "-L", f"127.0.0.1:8765:/home/{usuario}/webpage_nueva/previa.sock",
             "--", destino, remoto]
    print("Paquete verificado. Introduce la contraseña SSH solo en la terminal si se solicita.")
    lista = cerrado = False
    with subprocess.Popen(orden, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as ssh:
        try:
            ssh.stdin.write(codigo)
            ssh.stdin.write(datos)
            ssh.stdin.flush()
            for linea in ssh.stdout:
                mensaje = linea.decode("utf-8", "replace").strip()
                if mensaje == "Ensayo cerrado. Retorno verificado.":
                    print(mensaje, flush=True)
                    cerrar_tunel(ssh)
                    cerrado = True
                    break
                if mensaje != "LISTA":
                    print(mensaje, flush=True)
                    continue
                verificar_tunel()
                lista = True
                print("Vista privada verificada en http://127.0.0.1:8765/fisica-rm/ (máximo 30 minutos).")
                print("Deja abierta esta ventana. Pulsa Intro para cerrar la prueba.", flush=True)
                Thread(target=esperar_intro, args=(ssh,), daemon=True).start()
        finally:
            if not ssh.stdin.closed:
                ssh.stdin.close()
    if not (lista and cerrado):
        raise RuntimeError("Ensayo incompleto. Revisa el último mensaje de la terminal.")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError) as exc:
        sys.exit(str(exc))
