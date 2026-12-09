"""Solo para envío por SSH desde el descargador. No mostrar datos en la consola."""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import zipfile


def ejecutar(*orden):
    """Reservar la salida para el archivo privado y no reenviar errores con datos."""
    try:
        p = subprocess.run(orden, capture_output=True, timeout=30, stdin=subprocess.DEVNULL,
                           env=dict(os.environ, LC_ALL="C", PYTHONDONTWRITEBYTECODE="1",
                                    PIP_DISABLE_PIP_VERSION_CHECK="1", SYSTEMD_PAGER="cat"))
        return p.stdout if p.returncode == 0 else b""
    except (OSError, subprocess.TimeoutExpired):
        return b""


def recopilar(base, nginx, activa=False):
    """Seleccionar los servicios y la configuración sin escribir archivos en la VM."""
    archivos, permisos, pendientes, estado = {}, {}, [], {}

    def guardar(nombre, datos):
        if not datos.strip():
            pendientes.append(nombre)
        elif len(datos) > 8 * 1024**2:
            raise ValueError("Configuración demasiado grande.")
        else:
            archivos[nombre] = datos

    def leer(ruta, nombre, limite):
        # Conservar los destinos de los enlaces sin leer archivos fuera del árbol autorizado.
        try:
            real = ruta.resolve(strict=True)
            if (ruta.parent == nginx / "modules-enabled" and ruta.is_symlink()
                    and real.parent == Path("/usr/share/nginx/modules-available") and real.suffix == ".conf"):
                pass  # Ubuntu instala fuera de /etc/nginx las definiciones de módulos habilitados.
            elif (ruta == base / "Media" and ruta.is_symlink() and real == base.parent / "Media"
                  and real.is_dir() and os.readlink(ruta) == str(real)):
                pass  # 8.10.2. Solo registrar los permisos del directorio compartido.
            elif (activa and ruta.parent == nginx / "sites-enabled" and ruta.is_symlink()
                  and real == Path("/etc/radiologymodels/nueva.conf") and real.stat().st_uid == 0):
                pass  # Único destino externo permitido después de la conmutación.
            else:
                real.relative_to(limite)
            info = real.stat()
            permisos[nombre] = dict(modo=oct(stat.S_IMODE(info.st_mode)), uid=info.st_uid,
                                    gid=info.st_gid, enlace=os.readlink(ruta) if ruta.is_symlink() else None)
            if stat.S_ISDIR(info.st_mode):
                return
            if not stat.S_ISREG(info.st_mode) or info.st_size > 2 * 1024**2:
                raise ValueError()
            guardar(nombre, real.read_bytes())
        except (ValueError, OSError, RuntimeError):
            pendientes.append(nombre)

    for ruta in ("secrets/.env", "Webb/secrets/.env", ".", "Media", "static", "appprojectenv"):
        leer(base / ruta, "proyecto/" + ruta, base)
    for patron in ("nginx.conf", "mime.types", "*_params", "*.conf", "sites-enabled/*",
                   "sites-available/*", "conf.d/*.conf", "snippets/*.conf", "modules-enabled/*.conf"):
        for ruta in sorted(nginx.glob(patron)):
            nombre = "nginx/" + ruta.relative_to(nginx).as_posix()
            if nombre not in permisos and ruta.suffix.lower() not in (".key", ".pem", ".pfx", ".p12"):
                leer(ruta, nombre, nginx)
    # Solo validar y leer. Si sudo exige contraseña, informar de la omisión sin solicitarla.
    if activa:
        nueva = base.parent / "webpage_nueva"
        for n in ("privado/conexion.json", "privado/correo.json", "entorno-tls.conf"):
            leer(nueva / n, "activa/" + n, nueva)
        for raiz in (Path("/etc/radiologymodels"), Path("/opt/radiologymodels"),
                     Path("/etc/systemd/system/gunicorn-rm.service.d")):
            for p in sorted(raiz.iterdir()):
                if p.is_symlink() or p.stat().st_uid != 0 or p.stat().st_mode & 0o022:
                    raise RuntimeError("Revisar controles.")
                if p in (Path("/etc/radiologymodels/enlace.original"), Path("/etc/radiologymodels/sitio.original")):
                    guardar("activa" + str(p), ejecutar("sudo", "-n", "/bin/cat", str(p)))
                else:
                    leer(p, "activa" + str(p), raiz)
        leer(Path("/etc/systemd/system/gunicorn-rm.service"), "activa/gunicorn-rm.service", Path("/etc/systemd/system"))
        guardar("activa/gunicorn-efectivo.txt", ejecutar("systemctl", "cat", "gunicorn-rm.service"))
        guardar("activa/dependencias.txt", ejecutar(str(nueva / "entorno/bin/python"), "-B", "-m", "pip", "freeze", "--all"))
    efectiva = ejecutar("sudo", "-n", "/usr/sbin/nginx", "-T")
    guardar("auditoria/nginx-efectivo.txt", efectiva)
    estado["nginx_validado"] = bool(efectiva)
    for servicio in ("nginx.service", "gunicorn.service", "gunicorn.socket"):
        unidad = ejecutar("systemctl", "cat", servicio)
        if unidad or servicio != "gunicorn.socket":
            guardar("systemd/" + servicio + ".txt", unidad)
            guardar("systemd/" + servicio + ".estado", ejecutar(
                "systemctl", "show", servicio, "-p", "FragmentPath", "-p", "DropInPaths",
                "-p", "User", "-p", "Group", "-p", "WorkingDirectory", "-p", "UnitFileState",
                "-p", "EnvironmentFiles"))
        estado[servicio] = ejecutar("systemctl", "is-active", servicio).strip() == b"active"
    cron = ejecutar("crontab", "-l")
    guardar("cron/usuario.txt", cron)
    tareas = [l.lower() for l in cron.splitlines() if not l.lstrip().startswith(b"#")
              and (b"webpage" in l or b"appprojectenv" in l)]
    estado["tareas_web"] = len(tareas)
    estado["tareas_drive"] = sum(b"drive" in l for l in tareas)
    estado["tareas_pg_dump"] = sum(b"pg_dump" in l for l in tareas)
    python = str(base / "appprojectenv/bin/python")
    guardar("inventario/python.txt", ejecutar(python, "-B", "--version"))
    guardar("inventario/pip-freeze.txt", ejecutar(python, "-B", "-m", "pip", "freeze", "--all"))
    guardar("inventario/pip-check.txt", ejecutar(python, "-B", "-m", "pip", "check"))
    guardar("inventario/paquetes.tsv", ejecutar("dpkg-query", "-W"))
    guardar("inventario/sistema.txt", ejecutar("cat", "/etc/os-release"))
    pg = ejecutar("pg_dump", "--version")
    version = re.search(rb"PostgreSQL\)\s+([0-9]+)", pg)
    estado["pg_dump"] = int(version[1]) if version else None
    for etiqueta, ruta in (("portada", "/"), ("js", "/static/radiologymodels-v1.js"),
                           ("css", "/static/assets/css/radiologymodels-v1.css")):
        codigo = ejecutar("curl", "-q", "--noproxy", "*", "--silent", "--max-time", "8",
                          "--resolve", "radiologymodels.com:443:127.0.0.1", "--output", "/dev/null",
                          "--write-out", "%{http_code}", "https://radiologymodels.com" + ruta)
        estado[etiqueta] = int(codigo) if re.fullmatch(rb"\d{3}", codigo) else None
    guardar("inventario/permisos.json", json.dumps(permisos, indent=2).encode())
    informe = dict(estado=estado, pendientes=pendientes,
                   sha256={n: hashlib.sha256(d).hexdigest() for n, d in archivos.items()})
    salida = io.BytesIO()
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
        for nombre, datos in archivos.items():
            z.writestr(nombre, datos)
        z.writestr("inventario.json", json.dumps(informe, indent=2))
    return salida.getvalue()


if __name__ == "__main__":
    base = Path.cwd()
    if (sys.argv[1:] not in (["--canal-ssh"], ["--canal-ssh", "--activa"]) or sys.stdout.isatty() or os.getuid() == 0
            or base != Path.home() / "webpage" or not (base / "Webb/wsgi.py").is_file()):
        sys.exit("Utilizar el descargador desde Windows con el usuario de la web.")
    try:
        sys.stdout.buffer.write(recopilar(base, Path("/etc/nginx"), activa="--activa" in sys.argv))
    except Exception:
        sys.exit("No se pudo completar la lectura. Revisar rutas y permisos de la VM.")
