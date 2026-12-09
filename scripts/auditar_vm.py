"""Inventario 7.3 para Linux. Ejecutar sin sudo desde el directorio de manage.py."""

import ast
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path


def consultar(*orden):
    """Descartar los errores del sistema para no incluir detalles privados en el informe."""
    try:
        resultado = subprocess.run(orden, capture_output=True, text=True, timeout=8,
                                   env={**os.environ, "LC_ALL": "C", "GIT_OPTIONAL_LOCKS": "0"})
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return resultado.stdout.strip() if resultado.returncode == 0 else ""


def permisos(ruta):
    """Las capacidades corresponden al usuario de la sesión, no necesariamente a Gunicorn."""
    try:
        info = ruta.stat()
    except OSError:
        return "ausente o inaccesible"
    acceso = "".join(letra if os.access(ruta, modo) else "-"
                     for letra, modo in zip("rwx", (os.R_OK, os.W_OK, os.X_OK)))
    return f"{stat.filemode(info.st_mode)} uid={info.st_uid} gid={info.st_gid} sesión={acceso}"


def rutas_nginx(texto, base):
    """Extraer solo rutas locales simples, sin volcar cabeceras, claves ni upstreams."""
    limpio = re.sub(r"#.*", "", texto)
    if not re.search(r"\bserver_name\s+[^;]*\bradiologymodels\.com(?=[\s;])", limpio):
        return set()
    rutas = set()
    # En un bloque simple, root añade la URI completa y alias sustituye el prefijo.
    # Para expresiones regulares o bloques anidados conservamos el aviso conservador.
    bloques = list(re.finditer(r"\blocation\s+(?:\^~\s+)?(/[A-Za-z0-9_./-]*)\s*\{([^{}]*)\}", limpio))
    for directiva in re.finditer(r"\b(alias|root)\s+(/[A-Za-z0-9_./-]+)\s*;", limpio):
        tipo, ruta = directiva.groups()
        destino = Path(ruta)
        if tipo == "root":
            for bloque in bloques:
                if bloque.start(2) <= directiva.start() < bloque.end(2):
                    prefijo = bloque.group(1)
                    if prefijo.endswith("/"):
                        destino = destino / prefijo.lstrip("/")
                    break
        destino = destino.resolve()
        riesgo = any(privada == destino or destino in privada.parents or privada in destino.parents
                     for privada in ((base / nombre).resolve() for nombre in
                                     ("MediaPrivada", ".local", "secrets", "Webb/secrets")))
        rutas.add((tipo, str(destino), riesgo))
    return rutas


def dependencias(base):
    """Localizar importaciones explícitas sin ejecutar el código ni recorrer medios o entornos."""
    candidatos = set(("apscheduler google googleapiclient google_auth_oauthlib google_auth_httplib2 "
                      "oauth2client pydrive2 fitz PyPDF2 pandas numpy openpyxl selenium schedule "
                      "psycopg2 gunicorn pytz yaml cryptography OpenSSL dash plotly").split())
    encontrados = set()
    revisados = omitidos = 0
    for raiz, carpetas, archivos in os.walk(base):
        carpetas[:] = [c for c in carpetas if not c.startswith(".") and c not in {
            "Media", "MediaPrivada", "static", "secrets", "node_modules", "__pycache__", "appprojectenv"
        } and not (Path(raiz) / c / "pyvenv.cfg").exists()]
        for nombre in archivos:
            ruta = Path(raiz) / nombre
            if not nombre.endswith(".py") or ruta.is_symlink():
                continue
            try:
                arbol = ast.parse(ruta.read_bytes())
            except (OSError, SyntaxError, ValueError):
                omitidos += 1
                continue
            revisados += 1
            for nodo in ast.walk(arbol):
                if isinstance(nodo, ast.Import):
                    encontrados.update(alias.name.split(".")[0] for alias in nodo.names)
                elif isinstance(nodo, ast.ImportFrom) and nodo.module and not nodo.level:
                    encontrados.add(nodo.module.split(".")[0])
    print("Archivos Python analizados / omitidos", revisados, omitidos)
    print("Importaciones de interés", sorted(candidatos & encontrados))


def configuracion(base):
    """Comparar solo presencia e igualdad, sin mostrar valores ni abrir conexiones."""
    try:
        from dotenv import dotenv_values
        a, b = [dotenv_values(base / carpeta / ".env", interpolate=False)
                for carpeta in ("secrets", "Webb/secrets")]
    except (ImportError, OSError, UnicodeError, TypeError):
        print("Comparación de configuración pendiente.")
        return
    for clave in ("DB_HOST", "DB_NAME", "DB_USER", "DB_PORT"):
        estado = "sin confirmar"
        if a.get(clave) and b.get(clave):
            estado = "igual" if a[clave] == b[clave] else "distinto"
        print(clave, estado)
    # El servicio puede sobrescribir los valores del archivo. No mostrar ExecStart ni Environment.
    inicio = consultar("systemctl", "show", "gunicorn", "-p", "ExecStart", "--value")
    print("Gunicorn apunta a appprojectenv", str(base / "appprojectenv/bin/gunicorn") in inicio
          if inicio else "sin confirmar")
    cron = consultar("crontab", "-l")
    tareas = [linea for linea in cron.splitlines() if linea.strip() and not linea.lstrip().startswith("#")]
    print("Tareas de usuario que citan el proyecto o el entorno",
          sum("webpage" in linea or "appprojectenv" in linea for linea in tareas) if cron else "sin confirmar")
    # Las órdenes completas pueden incluir contraseñas o URL con tokens.
    for numero, linea in enumerate(tareas, 1):
        if "webpage" in linea or "appprojectenv" in linea:
            pistas = [nombre for nombre in ("pg_dump", "backup", "rsync", "tar", "python",
                                              "manage.py", "azcopy", "rclone", "gunicorn")
                      if re.search(r"(?<!\w)" + re.escape(nombre) + r"(?!\w)", linea, re.I)]
            print("Tarea", numero, "indicadores", pistas or "sin clasificar")


def main():
    base = Path.cwd()
    if sys.platform != "linux" or not (base / "manage.py").is_file() or not (base / "Webb").is_dir():
        sys.exit("Ejecutar en Linux desde la carpeta de RadiologyModels que contiene manage.py.")
    print("Python", sys.version.split()[0], "UID de sesión", os.getuid())
    dependencias(base)
    configuracion(base)
    revision = consultar("git", "rev-parse", "--short=12", "HEAD")
    print("Revisión Git", revision if re.fullmatch("[a-f0-9]{12}", revision) else "sin confirmar")
    for unidad in ("nginx", "gunicorn", "postgresql"):
        estado = consultar("systemctl", "show", unidad, "-p", "ActiveState", "--value")
        print(unidad, estado or "sin confirmar")
    for propiedad in ("User", "Group", "WorkingDirectory"):
        valor = consultar("systemctl", "show", "gunicorn", "-p", propiedad, "--value")
        print("Gunicorn", propiedad, valor or "sin confirmar")
    for nombre in (".", "static", "Media", "MediaPrivada", ".local", ".local/transferencias",
                   "secrets/.env", "Webb/secrets/.env"):
        print(nombre, permisos(base / nombre))
    print("Espacio disponible en el proyecto (MiB)", shutil.disk_usage(base).free // 2**20)

    # Inspección parcial de ficheros legibles. Los includes y variables requieren revisión.
    rutas = set()
    for patron in ("sites-enabled/*", "conf.d/*.conf"):
        for archivo in Path("/etc/nginx").glob(patron):
            if archivo.is_file():
                try:
                    rutas.update(rutas_nginx(archivo.read_text(errors="replace"), base))
                except OSError:
                    continue
    for tipo, ruta, riesgo in sorted(rutas):
        print("Nginx", tipo, ruta, "REVISAR POSIBLE SOLAPAMIENTO" if riesgo else "")
    if not rutas:
        print("Rutas Nginx sin confirmar.")
    # Solo se cuentan indicios. Un temporizador no acredita una copia recuperable.
    timers = consultar("systemctl", "list-timers", "--all", "--no-legend", "--no-pager")
    indicios = sum(bool(re.search(r"backup|pg_dump|restic|borg|respaldo", linea, re.I))
                   for linea in timers.splitlines())
    print("Temporizadores relacionados con copias", indicios if timers else "sin confirmar")
    print("Confirmar por separado conexión PostgreSQL, copias, retención y restauración.")


if __name__ == "__main__":
    main()
