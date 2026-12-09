"""Ventana única de 8.8.2 a 8.8.5. Windows con Python de Azure CLI en modo aislado."""
import argparse
from datetime import datetime
import getpass
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
from zipfile import ZipFile

SCRIPTS = Path(__file__).resolve().parent
RAIZ = SCRIPTS.parent
PROD = SCRIPTS / "produccion"
LOTE = RAIZ / ".local/candidato875-6f09ee4"
PYTHON = RAIZ / ".venv/Scripts/python.exe"
spec = importlib.util.spec_from_file_location("renovar", SCRIPTS / "renovar_copias.py")
copias = importlib.util.module_from_spec(spec)
spec.loader.exec_module(copias)
pg = copias.pg


def construir(usuario):
    sp.run([PYTHON, "-B", "-m", "scripts.preparar_mantenimiento", "--local", usuario], cwd=RAIZ, check=True)
    m = json.loads((LOTE / "manifiesto.json").read_bytes())
    control = {n: (LOTE / "control" / n).read_bytes() for n in m["control"]}
    fuentes = {n: (PROD / n).read_bytes() for n in (
        "instalar_881.py", "auditar_882.py", "datos_88.py", "migraciones.py",
        "operacion_rm.py", "comprobar_operacion.py")}
    docker = ["docker", "run", "--rm", "--network", "none", "--read-only",
              "--tmpfs", "/tmp:rw,mode=1777,size=2g", "-i", "-v", f"{LOTE}:/lote:ro",
              "-v", f"{PROD}:/pruebas:ro", "--entrypoint", "python",
              "radiologymodels-ensayo:retorno874", "-B"]
    inventario = json.loads(sp.check_output(docker + ["/pruebas/inventario_881.py"]))
    entrada = sp.check_output([PYTHON, "-B", "-m", "scripts.origen_migraciones"], cwd=RAIZ)
    with ZipFile(io.BytesIO(entrada)) as z:
        paquete = z.read("fisica.zip")
    # Probar exactamente los bytes que después se recibirán en la VM.
    sp.run(docker + ["/pruebas/probar_datos_88.py", "--compatibilidad"], input=paquete, check=True)
    datos = dict(usuario=usuario, control=control, scripts=fuentes, codigo=m["archivos"],
                 estaticos=inventario, tamano=len(paquete), sha=hashlib.sha256(paquete).hexdigest())
    return datos, paquete


def confirmar_copias(carpeta, resumen, acceso, frase, args):
    resumen["cierre"] = copias.ahora()
    resumen["web"] = copias.renovar_web(args.destino, args.anterior, carpeta / "web")
    resumen["inicio_pg"] = copias.ahora()
    archivo = pg.copiar(args.destino, acceso, frase, carpeta / "postgresql")
    resumen["fin_pg"] = copias.ahora()
    print("Probando restauración aislada…", flush=True)
    resultado = pg.ensayar(archivo, frase)
    if resultado != dict(tablas_public=69, migraciones=105, tipos_contenido=93):
        raise RuntimeError("La copia restaurada difiere del esquema ensayado.")
    resumen["postgresql"] = resultado
    (archivo.parent / "verificacion.json").write_text(json.dumps(resultado, indent=2), encoding="ascii")
    for ruta in (archivo, carpeta / "web/webpage.zip", carpeta / "configuracion/configuracion.rmenc"):
        with ruta.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != (ruta.parent / "SHA256.txt").read_text().split()[0]:
                raise RuntimeError("Falló la verificación final de una copia.")
    resumen["fin"] = copias.ahora()
    resumen["edicion_web_cerrada"] = True
    (carpeta / "resumen.json").write_text(json.dumps(resumen, indent=2), encoding="utf-8")
    print("Tres copias verificadas.", resultado, flush=True)


def ejecutar(args, datos, paquete):
    if not sys.stdin.isatty() or not args.anterior.is_file() or shutil.disk_usage(RAIZ.parent).free < args.anterior.stat().st_size + 2**30:
        raise RuntimeError("Revisar consola interactiva, ZIP previo y espacio disponible.")
    frase = getpass.getpass("Frase para cifrar configuración y PostgreSQL (mínimo 16 caracteres): ")
    if len(frase.strip()) < 16 or frase != getpass.getpass("Repite la frase: "):
        raise RuntimeError("Frase diferente o demasiado corta.")
    carpeta = RAIZ.parent / datetime.now().strftime("Mantenimiento-VM-%Y%m%d-%H%M%S")
    carpeta.mkdir()
    resumen = {"inicio": copias.ahora()}
    config = carpeta / "configuracion"
    informe = pg.config.guardar(pg.config.descargar(args.destino), frase, config)
    estado = informe["estado"]
    if (informe["faltan"] or informe["omisiones"] or not all(estado[k] for k in (
            "nginx_validado", "nginx.service", "gunicorn.service", "gunicorn.socket"))
            or any(estado[k] != 200 for k in ("portada", "js", "css"))):
        raise RuntimeError("Revisar los servicios antes de continuar.")
    resumen["configuracion"] = copias.ahora()
    acceso = pg.credenciales(config / "configuracion.rmenc", frase)
    datos["alias"] = pg.normalizar_host(acceso[0], privado=True)
    datos["servidor"], datos["ip"] = pg.servidor_azure(acceso[0])
    programa = ("DATOS = " + ascii(datos) + "\n").encode() + (PROD / "activar_88.py").read_bytes()
    compile(programa, "activar_88.py", "exec")
    remoto = ("cd / && exec sudo -n /usr/bin/python3 -I -B -u -c 'import sys; "
              f'exec(compile(sys.stdin.buffer.read({len(programa)}),"activar_88.py","exec"))' + "'")
    orden = ["ssh", "-T", "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
             "-o", "ForwardAgent=no", "-o", "ClearAllForwardings=yes", "-o", "ConnectTimeout=20",
             "-o", "ServerAliveInterval=20", "--", args.destino, remoto]
    print("Conectando para verificar la VM. Mantén esta consola abierta.", flush=True)
    with sp.Popen(orden, stdin=sp.PIPE, stdout=sp.PIPE) as ssh:
        cierre = completa = False
        try:
            ssh.stdin.write(programa + paquete)
            ssh.stdin.flush()
            for linea in ssh.stdout:
                texto = linea.decode("utf-8", errors="replace").strip()
                print(texto, flush=True)
                if texto == "LECTURA_VERIFICADA" and not cierre:
                    cierre = True
                    confirmar_copias(carpeta, resumen, acceso, frase, args)
                    ssh.stdin.write(b"COPIAS_VERIFICADAS\n")
                    ssh.stdin.flush()
                if texto == "NUEVA_VERIFICADA":
                    completa = True
        finally:
            ssh.stdin.close()
            for linea in ssh.stdout:
                print(linea.decode(errors="replace").strip())
        if ssh.wait() or not completa or not cierre:
            raise RuntimeError("Intervención incompleta. Revisar la última etapa antes de repetir.")
    (carpeta / "activacion.json").write_text(json.dumps(dict(fin=copias.ahora(), nueva=True)), encoding="ascii")
    print("Activación verificada.", carpeta)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--activar", action="store_true")
    parser.add_argument("destino")
    parser.add_argument("anterior", type=Path)
    args = parser.parse_args()
    if not re.fullmatch(r"[a-z_][a-z0-9_-]*@[a-zA-Z0-9.-]+", args.destino):
        parser.error("Se requiere usuario@servidor.")
    try:
        datos, paquete = construir(args.destino.split("@")[0])
        if args.activar:
            ejecutar(args, datos, paquete)
        else:
            print("Ensayo local completado sin SSH.")
    except Exception as error:
        sys.exit("Operación interrumpida. " + (str(error) if type(error) == RuntimeError else type(error).__name__))
