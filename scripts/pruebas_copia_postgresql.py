"""Prueba de integración local con TLS y credenciales sintéticas. No abre ninguna sesión SSH."""
from contextlib import nullcontext
import datetime
import importlib.util
from pathlib import Path
import secrets
import subprocess
import tempfile
import time
from unittest.mock import patch

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

spec = importlib.util.spec_from_file_location("pg", Path(__file__).with_name("copiar_postgresql.py"))
pg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pg)
HOST = "prueba.invalid"
DOCKER = ["docker", "--context", "desktop-linux"]


def certificado(carpeta):
    """Generar una identidad TLS efímera válida solo para el dominio ficticio."""
    llave = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    nombre = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, HOST)])
    ahora = datetime.datetime.now(datetime.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(nombre).issuer_name(nombre)
            .public_key(llave.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(ahora - datetime.timedelta(minutes=5))
            .not_valid_after(ahora + datetime.timedelta(hours=1))
            .add_extension(x509.SubjectAlternativeName([x509.DNSName(HOST)]), critical=False)
            .sign(llave, hashes.SHA256()))
    (carpeta / "tls.crt").write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    (carpeta / "tls.key").write_bytes(llave.private_bytes(serialization.Encoding.PEM,
                                         serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))


INICIO = """
set -eu
cp /cert/tls.key /tmp/servidor.key
chmod 600 /tmp/servidor.key
echo sintetica >/tmp/frase
initdb --no-locale -D /tmp/base -A scram-sha-256 --auth-local=trust --pwfile=/tmp/frase >/dev/null
echo 'hostssl postgres postgres 0.0.0.0/0 scram-sha-256' >> /tmp/base/pg_hba.conf
exec postgres -D /tmp/base -c listen_addresses='*' -c ssl=on -c ssl_cert_file=/cert/tls.crt -c ssl_key_file=/tmp/servidor.key -k /tmp
"""


def probar_configuracion(raiz):
    """Probar la lectura de las dos rutas con una configuración temporal sin datos reales."""
    spec_remoto = importlib.util.spec_from_file_location("remoto", Path(__file__).with_name("inventario_configuracion.py"))
    remoto = importlib.util.module_from_spec(spec_remoto)
    spec_remoto.loader.exec_module(remoto)
    for nombre in ("secrets/.env", "Webb/secrets/.env", "nginx/nginx.conf", "nginx/sites-enabled/web"):
        ruta = raiz / nombre
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text("DB_HOST=prueba.postgres.database.azure.com\nDB_NAME=demo\n"
                        "DB_USER=lector\nDB_PASSWORD='sintetica & 1'\n", encoding="utf-8")
    for nombre in ("Media", "static", "appprojectenv"):
        (raiz / nombre).mkdir()
    with patch.object(remoto, "ejecutar", return_value=b"active"):
        datos = remoto.recopilar(raiz, raiz / "nginx")
    archivo = raiz / "ajustes.rmenc"
    frase = secrets.token_hex(18)
    archivo.write_bytes(pg.config.cifrar(datos, frase))
    assert pg.credenciales(archivo, frase) == ["prueba.postgres.database.azure.com", "demo", "lector", "sintetica & 1"]


def probar_destino(raiz):
    """Simular la lectura que hace WSGI, incluida la expansión de variables del archivo."""
    host = "prueba.postgres.database.azure.com"
    acceso = [host, "demo", "lector", "sintetica"]
    assert pg.normalizar_host("  " + host.upper() + ".:5432  ") == host
    for valor in (host + ".externo", "usuario@" + host, host + ":5433", host + "\n", "localhost"):
        assert pg.normalizar_host(valor) is None
    ruta = raiz / "Webb/secrets/.env"
    contenido = "NOMBRE=prueba\nDB_HOST=$" + "{NOMBRE}.postgres.database.azure.com\nDB_NAME=demo\nDB_USER=lector\n"
    ruta.write_text(contenido, encoding="utf-8")
    # Windows ejecuta aquí el mismo programa que la VM recibe por SSH.
    cmd = [str(pg.config.RAIZ / ".venv/Scripts/python.exe"), "-I", "-B", "-c", pg.COMPROBAR_VM]
    linea = subprocess.run(cmd, input=b"", cwd=raiz, capture_output=True, check=True).stdout
    pg.contrastar_vm(linea, acceso)
    for posicion in (0, 1, 2):
        distinto = acceso.copy()
        distinto[posicion] = "otro.postgres.database.azure.com"
        try:
            pg.contrastar_vm(linea, distinto)
        except RuntimeError:
            continue
        raise AssertionError("El contraste aceptó una identidad distinta.")
    zona = "prueba.private.postgres.database.azure.com"
    alias = "registro." + zona
    zona_id = "/subscriptions/demo/resourceGroups/grupo/providers/Microsoft.Network/privateDnsZones/" + zona
    servidor = dict(state="Ready", version="18", fullyQualifiedDomainName=host,
                    network=dict(privateDnsZoneArmResourceId=zona_id, delegatedSubnetResourceId="subred"))
    ip = "10.1.1.5"
    registro = dict(fqdn=alias + ".", id=zona_id + "/A/registro", aRecords=[{"ipv4Address": ip}])
    with patch.object(pg, "consultar_azure", side_effect=[[servidor], [registro]]):
        assert pg.servidor_azure(alias) == (host, ip)
    assert pg.normalizar_host(alias) is None
    assert pg.normalizar_host(alias, privado=True) == alias
    privado = [alias, *acceso[1:]]
    ruta.write_text(contenido.replace("prueba.postgres.database.azure.com", alias)
                    .replace("$" + "{NOMBRE}.postgres.database.azure.com", alias), encoding="utf-8")
    simular_dns = "import socket; socket.getaddrinfo=lambda *a: [(0,0,0,'',('10.1.1.5',5432))]\n"
    linea_privada = subprocess.run(cmd[:-1] + [simular_dns + pg.COMPROBAR_VM, host],
                                   input=b"", cwd=raiz, capture_output=True, check=True).stdout
    evidencia = pg.json.loads(linea_privada)
    assert evidencia[0] == alias and evidencia[4] == [[ip], [ip]]
    pg.contrastar_vm(pg.json.dumps(evidencia), privado, ip)
    for dns in (None, [[], []], [[ip], ["10.1.1.6"]], [["10.1.1.6"], ["10.1.1.6"]]):
        evidencia[4] = dns
        try:
            pg.contrastar_vm(pg.json.dumps(evidencia), privado, ip)
        except RuntimeError:
            continue
        raise AssertionError("El contraste aceptó una resolución DNS discordante.")
    for lista, registros in (([], []), ([servidor] * 2, []), ([servidor], []),
                             ([servidor], [registro] * 2), ([servidor], [dict(registro, id="/otro")]),
                             ([servidor], [dict(registro, fqdn="ajeno." + zona)])):
        with patch.object(pg, "consultar_azure", side_effect=[lista, registros]):
            try:
                pg.servidor_azure(alias)
            except RuntimeError:
                continue
            raise AssertionError("Inventario DNS erróneo o ambiguo.")


def probar(raiz):
    probar_configuracion(raiz)
    probar_destino(raiz)
    tls = raiz / "tls"
    tls.mkdir()
    certificado(tls)
    contenedor = subprocess.check_output(DOCKER + ["run", "--rm", "-d", "--pull=never", "--user", "postgres",
        "--read-only", "--tmpfs", "/tmp:rw,mode=1777", "-p", "127.0.0.1::5432", "-v", str(tls) + ":/cert:ro",
        "--entrypoint", "sh", pg.IMAGEN, "-c", INICIO], text=True).strip()
    try:
        puerto = int(subprocess.check_output(DOCKER + ["port", contenedor, "5432/tcp"]).split(b":")[-1])
        for _ in range(50):
            if not subprocess.run(DOCKER + ["exec", contenedor, "pg_isready", "-h", "/tmp"],
                                  capture_output=True).returncode:
                break
            time.sleep(0.3)
        subprocess.run(DOCKER + ["exec", contenedor, "psql", "-h", "/tmp", "-d", "postgres", "-v",
            "ON_ERROR_STOP=1", "-c", """CREATE TABLE django_content_type(id int PRIMARY KEY);
            INSERT INTO django_content_type VALUES(1),(2);
            CREATE TABLE django_migrations(id int REFERENCES django_content_type);
            INSERT INTO django_migrations VALUES(1),(2),(1);
            CREATE TABLE prueba AS SELECT md5(i::text) FROM generate_series(1,80000) i;"""], check=True)
        frase = secrets.token_hex(20)
        with patch.object(pg, "tunel", return_value=nullcontext((puerto, HOST))), \
             patch.object(pg.certifi, "where", return_value=str(tls / "tls.crt")):
            archivo = pg.copiar("solo-simulacion", ["registro.prueba.private.postgres.database.azure.com", "postgres", "postgres", "sintetica"], frase, raiz / "salida")
        assert archivo.stat().st_size > pg.BLOQUE
        assert pg.ensayar(archivo, frase) == dict(tablas_public=3, migraciones=3, tipos_contenido=2)
        for intento in ("incorrecta", frase):
            if intento == frase:
                datos = bytearray(archivo.read_bytes())
                datos[-20] ^= 1
                archivo.write_bytes(datos)
            try:
                pg.leer(archivo, intento)
            except pg.InvalidTag:
                continue
            raise AssertionError("El lector aceptó una copia alterada o una contraseña incorrecta.")
        print("Pruebas de TLS, cifrado, restauración y rechazo de errores correctas.")
    finally:
        subprocess.run(DOCKER + ["stop", "-t", "2", contenedor], check=True, stdout=subprocess.DEVNULL)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        probar(Path(d))
