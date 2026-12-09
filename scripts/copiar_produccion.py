"""Copia posterior al cambio. No cerrar la web ni escribir en la VM."""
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
spec = importlib.util.spec_from_file_location("renovar", SCRIPTS / "renovar_copias.py")
copias = importlib.util.module_from_spec(spec)
spec.loader.exec_module(copias)
pg = copias.pg
ensayo = copias.modulo("ensayar_migraciones")
CODIGO = "codigo-6f09ee4/"


def guardar(ruta, datos):
    with ruta.open("xb") as f:
        f.write(datos)
    digest = hashlib.sha256(datos).hexdigest()
    (ruta.parent / "SHA256.txt").write_text(digest + "  " + ruta.name + "\n", encoding="ascii")
    ensayo.comprobar(ruta)


def descargar(host):
    orden = ["ssh", "-T", "-o", "StrictHostKeyChecking=yes", "-o", "UpdateHostKeys=no",
             "-o", "ClearAllForwardings=yes", "-o", "ForwardAgent=no", "-o", "ConnectTimeout=20",
             "-o", "ServerAliveInterval=20", "--", host,
             "cd ~/webpage_nueva && entorno/bin/python -I -B -"]
    print("Leyendo la versión instalada, estáticos y medios privados por SSH…", flush=True)
    return sp.check_output(orden, input=(SCRIPTS / "produccion/archivar_89.py").read_bytes())


def comprobar_activa(datos):
    manifiesto = json.loads((RAIZ / ".local/candidato875-6f09ee4/manifiesto.json").read_bytes())
    with ZipFile(io.BytesIO(datos)) as z:
        huellas = json.loads(z.read("SHA256.json"))
        if sorted(z.namelist()) != sorted([*huellas, "SHA256.json"]):
            raise RuntimeError("Inventario de la instalación incorrecto.")
        for n, h in huellas.items():
            if (not n.startswith((CODIGO, "publico/static/")) or ".." in n.split("/")
                    or "\\" in n or ":" in n or hashlib.sha256(z.read(n)).hexdigest() != h):
                raise RuntimeError("Ruta o SHA-256 incorrectos.")
        codigo = {n[len(CODIGO):]: h for n, h in huellas.items() if n.startswith(CODIGO)
                  and not n.startswith((CODIGO + "MediaPrivada/", CODIGO + ".local/"))}
        estaticos = sum(n.startswith("publico/static/") for n in huellas)
        if codigo != manifiesto["archivos"] or estaticos != 1442:
            raise RuntimeError("La instalación difiere del lote comprobado en 8.7.5.")
        return dict(codigo=len(codigo), estaticos=estaticos,
                    privados=sum(n.startswith(CODIGO + "MediaPrivada/") for n in huellas),
                    auxiliares=sum(n.startswith(CODIGO + ".local/") for n in huellas))


def restaurar(carpeta, frase, publicacion=False):
    rutas = [carpeta / n for n in ("configuracion/configuracion.rmenc", "activa/instalacion.rmenc",
                                    "web/webpage.zip", "postgresql/base.rmenc")]
    for ruta in rutas:
        ensayo.comprobar(ruta)
    config, activa, web, base = rutas
    privada = pg.config.descifrar(config.read_bytes(), frase)
    comprobar_config(privada)
    datos = pg.config.descifrar(activa.read_bytes(), frase)
    estado = comprobar_activa(datos)
    medios = json.loads(ensayo.inventario(web))
    volcado = io.BytesIO()
    pg.leer(base, frase, volcado)
    cabecera = json.dumps([len(datos), medios]).encode() + b"\n"
    orden = pg.DOCKER + ["--network", "none", "--memory=6g", "--memory-swap=6g",
                         "--tmpfs=/tmp:rw,mode=1777,size=5g", "-v", str(SCRIPTS / "produccion") + ":/pruebas:ro",
                         "--entrypoint", "python", "radiologymodels-ensayo:retorno874", "-B", "/pruebas/restaurar_89.py"]
    if publicacion:
        orden.append("--publicacion")
    print("Restaurando PostgreSQL, código y figuras en Docker sin red…", flush=True)
    r = sp.run(orden, input=cabecera + datos + volcado.getvalue(), capture_output=True, timeout=600)
    if r.returncode:
        if r.stdout.splitlines() and r.stdout.splitlines()[-1].startswith(b"Error de restauraci"):
            print(r.stdout.splitlines()[-1].decode(errors="replace"))
        raise RuntimeError("Revisar el ensayo local. Se conservan las copias.")
    resultado = json.loads(r.stdout.splitlines()[-1])
    # La copia de borradores y una publicación posterior son dos estados completos distintos.
    editorial = tuple(resultado.get(n) for n in ("capitulos", "bloques", "figuras", "publicados", "visibles"))
    if (editorial not in ((16, 1088, 89, 0, 0), (15, 1085, 88, 15, 34))
            or not all(resultado.get(n) == v for n, v in dict(tablas=74, migraciones=133, fichas=34,
                    huellas=1138, rutas_ok=10, sin_archivo=0).items())
            or (publicacion and resultado.get("rutas_publicacion") != 137)):
        raise RuntimeError("El contenido restaurado difiere de los inventarios revisados.")
    return dict(instalacion=estado, restauracion=resultado, verificacion=copias.ahora())


def comprobar_config(datos):
    informe = pg.config.verificar(datos)
    with ZipFile(io.BytesIO(datos)) as z:
        requeridos = {"activa/" + n for n in ("privado/conexion.json", "privado/correo.json",
            "entorno-tls.conf", "gunicorn-rm.service", "gunicorn-efectivo.txt", "dependencias.txt",
            "etc/radiologymodels/nueva.conf", "etc/radiologymodels/anterior.conf",
            "etc/radiologymodels/enlace.original", "etc/radiologymodels/sitio.original",
            "etc/systemd/system/gunicorn-rm.service.d/operacion.conf", "opt/radiologymodels/operacion_rm.py",
            "opt/radiologymodels/gestionar_version.py")}
        if informe["faltan"] or informe["omisiones"] or requeridos.difference(z.namelist()):
            raise RuntimeError("La copia de configuración está incompleta.")
    return informe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    opciones = parser.add_mutually_exclusive_group(required=True)
    opciones.add_argument("--copiar")
    opciones.add_argument("--verificar", type=Path)
    parser.add_argument("--publicacion", action="store_true", help="Ensayar 137 rutas solo en la base desechable")
    parser.add_argument("--anterior", type=Path)
    args = parser.parse_args()
    if not sys.stdin.isatty():
        parser.error("Se necesita una consola interactiva.")
    if args.verificar:
        print(restaurar(args.verificar, getpass.getpass("Frase de esta copia: "), args.publicacion))
        return
    if args.publicacion:
        parser.error("--publicacion requiere --verificar")
    if not re.fullmatch(r"[a-z_][a-z0-9_-]*@[a-zA-Z0-9.-]+", args.copiar) or not args.anterior:
        parser.error("Indicar usuario@servidor y --anterior con el ZIP de la web.")
    if shutil.disk_usage(RAIZ.parent).free < args.anterior.stat().st_size + 2**30:
        raise RuntimeError("Revisar el espacio de copia.")
    frase = getpass.getpass("Frase para las tres copias cifradas (mínimo 16 caracteres): ")
    if len(frase.strip()) < 16 or frase != getpass.getpass("Repite la frase: "):
        raise RuntimeError("Frase demasiado corta o diferente.")
    carpeta = RAIZ.parent / datetime.now().strftime("Produccion-VM-%Y%m%d-%H%M%S")
    carpeta.mkdir()
    resumen = dict(inicio=copias.ahora(), edicion_web_cerrada=False)
    datos = pg.config.descargar(args.copiar, activa=True)
    resumen["configuracion"] = comprobar_config(datos)
    pg.config.guardar(datos, frase, carpeta / "configuracion")
    acceso = pg.credenciales(carpeta / "configuracion/configuracion.rmenc", frase)
    activa = descargar(args.copiar)
    (carpeta / "activa").mkdir()
    guardar(carpeta / "activa/instalacion.rmenc", pg.config.cifrar(activa, frase))
    print("Instalación cifrada.", comprobar_activa(activa), flush=True)
    del activa
    resumen["web"] = copias.renovar_web(args.copiar, args.anterior, carpeta / "web")
    pg.copiar(args.copiar, acceso, frase, carpeta / "postgresql")
    resumen.update(restaurar(carpeta, frase))
    (carpeta / "resumen.json").write_text(json.dumps(resumen, indent=2), encoding="utf-8")
    print("Copia de producción restaurada y verificada.", carpeta)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        sys.exit("Copia incompleta. " + (str(error) if type(error) == RuntimeError else type(error).__name__))
