"""Supervisor privado de 8.6. Se ejecuta por la entrada de SSH o en Docker."""
from contextlib import closing, contextmanager
import fcntl
import hashlib
from http.client import HTTPConnection
from io import BytesIO
import os
from pathlib import Path
import secrets
import select
import signal
import socket
import ssl
import stat
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
import time
from zipfile import ZipFile

JS = "/static/radiologymodels-v1.js"
CSS = "/static/assets/css/radiologymodels-v1.css"


def exigir(ok, motivo):
    if not ok:
        raise RuntimeError(motivo)


def privada(p):
    info = p.lstat()
    exigir(stat.S_ISDIR(info.st_mode) and info.st_uid == os.geteuid()
           and stat.S_IMODE(info.st_mode) == 0o700 and p.resolve() == p,
           f"Revisar permisos o enlaces en {p.name}.")


def inventario(carpeta):
    """No seguir enlaces ni aceptar archivos inesperados al repetir el ensayo."""
    resultado = {}
    for ruta in carpeta.rglob("*"):
        exigir(not ruta.is_symlink() and ruta.owner() == carpeta.owner(), "Elemento ajeno o enlace.")
        if not ruta.is_dir():
            exigir(ruta.is_file() and ruta.stat().st_nlink == 1, "Archivo no ordinario.")
            with ruta.open("rb") as f:
                resultado[ruta.relative_to(carpeta)] = hashlib.file_digest(f, "sha256").digest()
    return resultado


def instalar(origen, destino, reservados=()):
    """Cada árbol se incorpora una sola vez. Una diferencia exige revisión manual."""
    esperado = inventario(origen)
    nombres = {p.name for p in origen.iterdir()}
    exigir(not nombres.intersection(reservados), "Colisión con carpetas privadas.")
    existentes = {p.name for p in destino.iterdir()} - set(reservados)
    exigir(existentes <= nombres, "Archivos inesperados en el destino.")
    for nombre in reservados:
        privada(destino / nombre)
    actual = inventario(destino)
    exigir(all(esperado.get(p) == h for p, h in actual.items()), "El destino contiene cambios.")
    for p in origen.iterdir():
        if p.name not in existentes:
            p.rename(destino / p.name)
    exigir(inventario(destino) == esperado, "El árbol instalado está incompleto.")
    print(destino.name, len(esperado), "archivos cotejados.", flush=True)


def estado():
    pids = []
    for servicio in ("nginx", "gunicorn"):
        sp.run(["systemctl", "is-active", "--quiet", servicio], check=True)
        pids.append(int(sp.check_output(["systemctl", "show", servicio, "-p", "MainPID", "--value"])))
    exigir(all(pid > 1 for pid in pids), "PID inesperado.")
    return pids


def recursos(pid):
    # RSS suma páginas compartidas varias veces. Es una instantánea, no una prueba de carga.
    pids = [str(pid)]
    try:
        pids.extend(Path(f"/proc/{pid}/task/{pid}/children").read_text().split())
    except PermissionError:
        print("Solo se puede medir el proceso principal", pid)
    kib = 0
    ticks = 0
    for p in pids:
        kib += int(Path(f"/proc/{p}/status").read_text().split("VmRSS:")[1].split()[0])
        campos = Path(f"/proc/{p}/stat").read_text().rsplit(")", 1)[1].split()
        ticks += int(campos[11]) + int(campos[12])
    return kib // 1024, ticks / os.sysconf("SC_CLK_TCK")


@contextmanager
def servicio(orden, ruta, entorno, cwd):
    """Solo parar el proceso iniciado aquí. Nunca usar pkill ni systemctl restart."""
    exigir(not ruta.exists() and not ruta.is_symlink(), "Socket ya ocupado.")
    with sp.Popen(orden, cwd=cwd, env=entorno, stdin=sp.DEVNULL, start_new_session=True,
                  stderr=sp.PIPE if "-p" in orden else None) as proceso:
        try:
            for _ in range(150):
                exigir(proceso.poll() is None, "El servicio de ensayo terminó antes de tiempo.")
                if ruta.is_socket():
                    yield proceso
                    return
                time.sleep(0.1)
            raise RuntimeError("Tiempo agotado esperando el socket.")
        finally:
            if proceso.poll() is None:
                proceso.terminate()
                try:
                    proceso.wait(timeout=15)
                except sp.TimeoutExpired:
                    os.killpg(proceso.pid, signal.SIGKILL)
                    proceso.wait()
            # Nginx sin privilegios intenta abrir su log predeterminado antes de leer -c.
            if proceso.stderr:
                for linea in proceso.stderr:
                    if b"could not open error log file" not in linea:
                        print(linea.decode(errors="replace").strip(), file=sys.stderr)


def consultar(ruta, version="nueva", esperado=200, metodo="GET", tls=None, host="127.0.0.1"):
    canal = socket.socket(socket.AF_UNIX)
    canal.settimeout(20)
    canal.connect(str(tls / "https.sock" if tls else ruta[0]))
    with closing(HTTPConnection(host, timeout=20)) as cliente:
        if tls:
            contexto = ssl.create_default_context(cafile=str(tls / "cert.pem"))
            canal = contexto.wrap_socket(canal, server_hostname="localhost")
        cliente.sock = canal
        cliente.request(metodo, ruta[1], headers={"Connection": "close"})
        r = cliente.getresponse()
        cuerpo = r.read()
        exigir(r.status == esperado and r.getheader("X-RM-Version") == version,
               f"{version} {ruta[1]} devolvió {r.status} o versión incorrecta.")
        return cuerpo


def configurar(tmp, raiz, version, docker, navegador):
    # El proxy anterior admite únicamente tres GET fijos, sin cookies ni credenciales.
    if version == "anterior":
        accion = ('return 200 "anterior";' if docker else """
            proxy_pass_request_headers off;
            proxy_pass_request_body off;
            proxy_set_header Content-Length "";
            proxy_set_header Host radiologymodels.com;
            proxy_ssl_server_name on;
            proxy_ssl_name radiologymodels.com;
            proxy_ssl_verify on;
            proxy_ssl_verify_depth 4;
            proxy_ssl_trusted_certificate /etc/ssl/certs/ca-certificates.crt;
            proxy_pass https://127.0.0.1:443;
        """)
        bloques = "".join(f"location = {p} {{ {accion} }}" for p in ("/", JS, CSS)) + "location / {return 404;}"
    else:
        bloques = f"""
        location /static/ {{ root {raiz}/publico; }}
        location /img/ {{ alias {tmp}/Media/; }}
        location / {{
            proxy_set_header Host 127.0.0.1;
            proxy_set_header Cookie "";
            proxy_set_header Authorization "";
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_pass http://unix:{tmp}/gunicorn.sock;
        }}"""
    extra = f"listen unix:{raiz}/previa.sock;" if navegador else ""
    configuracion = f"""
    daemon off;
    pid {tmp}/nginx.pid;
    error_log stderr crit;
    events {{ worker_connections 128; }}
    http {{
        access_log off;
        include /etc/nginx/mime.types;
        client_body_temp_path {tmp}/body;
        proxy_temp_path {tmp}/proxy;
        fastcgi_temp_path {tmp}/fastcgi;
        uwsgi_temp_path {tmp}/uwsgi;
        scgi_temp_path {tmp}/scgi;
        server {{
            listen unix:{tmp}/https.sock ssl;
            {extra}
            ssl_certificate {tmp}/cert.pem;
            ssl_certificate_key {tmp}/key.pem;
            ssl_protocols TLSv1.2 TLSv1.3;
            add_header X-RM-Version {version} always;
            add_header Cache-Control "no-store" always;
            add_header Referrer-Policy no-referrer always;
            add_header Content-Security-Policy "default-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; form-action 'none'; base-uri 'self'" always;
            if ($host != 127.0.0.1) {{ return 400; }}
            if ($request_method !~ ^(GET|HEAD)$) {{ return 405; }}
            proxy_hide_header Set-Cookie;
            {bloques}
        }}
    }}"""
    (tmp / "nginx.conf").write_text(configuracion)
    binario = (["/opt/proxy/lib/ld-musl-x86_64.so.1", "--library-path",
                "/opt/proxy/lib:/opt/proxy/usr/lib", "/opt/proxy/nginx"] if docker else ["/usr/sbin/nginx"])
    return binario + ["-p", str(tmp) + "/", "-c", str(tmp / "nginx.conf")]



def comprobar(tmp, raiz, navegador):
    def leer(url, **opciones):
        return consultar((None, url), tls=tmp, **opciones)

    exigir(b"/fisica-rm/" in leer("/"), "Falta la navegación a Física RM.")
    for ruta in ("/indice/", "/buscadorrx/", "/contacto/", "/algoritmosdiagnosticos/TIRADS/",
                 "/algoritmosdiagnosticos/ORADS/", "/post-radiologymodels/", "/Pensamiento_base/",
                 "/fisica-rm/", "/fisica-rm/laboratorio/", "/fisica-rm/capitulos/ensayo/"):
        leer(ruta)
    for modulo in (tmp / "modulos.txt").read_text().splitlines():
        leer("/fisica-rm/laboratorio/" + modulo + "/")
    for ruta in ("/MediaPrivada/ensayo.png", "/.local/transferencias/ensayo.zip",
                 "/Webb/settings.py", "/secrets/.env", "/privado/conexion.json"):
        leer(ruta, esperado=404)
    for ruta in (JS, CSS, "/static/fisicarm/editor/tiptap.min.js", "/img/ensayo.png"):
        original = tmp / "Media/ensayo.png" if ruta.startswith("/img/") else raiz / "publico" / ruta[1:]
        exigir(leer(ruta) == original.read_bytes(), "Recurso servido distinto al instalado.")
    leer("/", metodo="POST", esperado=405)
    leer("/", host="ajeno.invalid", esperado=400)
    if navegador:
        consultar((raiz / "previa.sock", "/fisica-rm/"))
    print("HTTPS privado, páginas, laboratorio, estáticos y restricciones verificados.", flush=True)


def ejecutar(raiz, tmp, paquete, auxiliares, docker, originales):
    codigo = raiz / "codigo"
    recursos_nuevos = tmp / "static"
    for p in (raiz, codigo, raiz / "publico", raiz / "publico/static"):
        privada(p)
    with ZipFile(BytesIO(paquete)) as z:
        # Se acepta exclusivamente el ZIP revisado. La huella se valida antes de descomprimir.
        exigir(len(z.namelist()) == 1572, "Paquete incompleto.")
        z.extractall(tmp / "codigo")
    instalar(tmp / "codigo", codigo, ("MediaPrivada", ".local"))
    for nombre in ("ajustes_previa.py", "datos_previa.py"):
        (tmp / nombre).write_text(auxiliares[nombre])
    entorno = dict(PATH="/usr/bin:/bin", HOME=str(tmp), TMPDIR=str(tmp), PYTHONDONTWRITEBYTECODE="1",
                   PYTHONPATH=str(tmp) + ":" + str(codigo), DJANGO_SETTINGS_MODULE="ajustes_previa",
                   CLAVE_PREVIA=secrets.token_urlsafe(64), RECURSOS_PREVIA=str(recursos_nuevos))
    sp.run([sys.executable, "-B", str(tmp / "datos_previa.py")], env=entorno, cwd=codigo, check=True)
    instalar(recursos_nuevos, raiz / "publico/static")
    entorno["RECURSOS_PREVIA"] = str(raiz / "publico/static")
    if docker:
        for nombre in ("key.pem", "cert.pem"):
            (tmp / nombre).write_bytes((Path("/cert") / nombre).read_bytes())
    else:
        sp.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost",
                "-keyout", "key.pem", "-out", "cert.pem"], cwd=tmp, stderr=sp.PIPE, check=True)

    def anterior():
        orden = configurar(tmp, raiz, "anterior", docker, False)
        with servicio(orden, tmp / "https.sock", entorno, tmp):
            for ruta in ("/", JS, CSS):
                exigir(consultar((None, ruta), "anterior", tls=tmp), "Respuesta anterior vacía.")
        print("Anterior verificada por el proxy privado.", flush=True)

    anterior()
    gunicorn = [sys.executable, "-m", "gunicorn", "--workers", "1", "--timeout", "60",
                "--no-control-socket", "--umask", "077", "--bind", f"unix:{tmp}/gunicorn.sock",
                "--log-level", "error", "Webb.wsgi:application"]
    # Volver a la original con la candidata detenida. Reiniciar solo los procesos del ensayo.
    for navegador in (False, True):
        with servicio(gunicorn, tmp / "gunicorn.sock", entorno, codigo) as servidor:
            orden = configurar(tmp, raiz, "nueva", docker, navegador)
            with servicio(orden, tmp / "https.sock", entorno, tmp) as proxy:
                inicios = {"Gunicorn nuevo": servidor.pid, "Nginx privado": proxy.pid}
                if not docker:
                    inicios.update(zip(("Nginx original", "Gunicorn original"), estado()))
                tiempo = time.monotonic()
                medidas = {k: recursos(int(p)) for k, p in inicios.items()}
                comprobar(tmp, raiz, navegador)
                if navegador:
                    duracion = time.monotonic() - tiempo
                    for k, p in inicios.items():
                        memoria, cpu = recursos(int(p))
                        print(k, memoria, "MiB RSS,", round(100 * (cpu - medidas[k][1]) / duracion, 1),
                              "% de un núcleo durante las consultas.")
                    disponible = Path("/proc/meminfo").read_text().split("MemAvailable:")[1].split()[0]
                    print("Disponibles", int(disponible) // 1024, "MiB.", flush=True)
                    if not docker:
                        exigir(estado() == originales, "Cambió un proceso original.")
                        print("LISTA", flush=True)
                        # EOF al cerrar SSH. Límite independiente por si se pierde el cliente.
                        fin = time.monotonic() + 1800
                        while time.monotonic() < fin:
                            if select.select([sys.stdin], [], [], 3)[0]:
                                break
                            exigir(servidor.poll() is None and proxy.poll() is None, "Servicio interrumpido.")
        if not navegador:
            anterior()
    anterior()


def main(paquete, huella, auxiliares, docker=False):
    originales = None
    def finalizar(signum, frame):
        raise SystemExit(1)

    for evento in (signal.SIGHUP, signal.SIGTERM):
        signal.signal(evento, finalizar)
    os.umask(0o077)
    exigir(hashlib.sha256(paquete).hexdigest() == huella, "SHA-256 incorrecto.")
    raiz = Path("/tmp/webpage_nueva") if docker else Path.home() / "webpage_nueva"
    privada(raiz)
    if not docker:
        exigir(os.geteuid() and Path(sys.prefix) == raiz / "entorno", "Entorno incorrecto.")
        originales = estado()
    with os.fdopen(os.open(raiz / ".ensayo.lock", os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600), "w") as bloqueo:
        fcntl.flock(bloqueo, fcntl.LOCK_EX | fcntl.LOCK_NB)
        exigir(not os.path.lexists(raiz / "previa.sock"), "Hay un socket previo. Revisar la sesión.")
        with TemporaryDirectory(dir=raiz, prefix="prueba-") as nombre:
            ejecutar(raiz, Path(nombre), paquete, auxiliares, docker, originales)
    if not docker:
        exigir(estado() == originales, "Cambió un servicio original.")
    print("Ensayo cerrado. Retorno verificado.", flush=True)
