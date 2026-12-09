"""Preparar en local el código candidato. No conecta con Azure ni incluye la copia de la VM."""
import hashlib
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory, mkdtemp
from zipfile import ZIP_DEFLATED, ZipFile

from scripts.replicar_vm import RAIZ, preparar

REVISION = "1d0086505c127745eb20420478ca78f2a5484e22"
APLICACIONES = {"algoritmos", "AVANCE", "blog", "BUSCADORRX", "cuestionario", "FISICARM",
                "MAS", "medicina", "placa", "RM", "TC", "Webb", "templates", "static"}


def incluir(ruta):
    """Excluir los auxiliares de la réplica y la configuración específica de desarrollo."""
    if ruta.as_posix() == "manage.py":
        return True
    if ruta.parts[0] not in APLICACIONES:
        return False
    if ruta.name in {"settings_local.py", "settings_test.py", "tests.py"} or ruta.name.startswith("test_"):
        return False
    if any(p.startswith(".") or p.lower() in {"secrets", "media", "mediaprivada"} for p in ruta.parts):
        raise ValueError("Ruta privada inesperada.")
    if ruta.suffix.lower() in {".pem", ".key", ".sqlite", ".sqlite3", ".env", ".zip", ".sql"}:
        raise ValueError("Extensión inesperada.")
    return True


def generar():
    """Fijar la revisión de Git aunque después se avance en la rama de desarrollo."""
    etiqueta = subprocess.check_output(["git", "rev-parse", "v2.0-fisica-rm^{commit}"], cwd=RAIZ, text=True)
    if etiqueta.strip() != REVISION:
        raise ValueError("La etiqueta no corresponde a la revisión ensayada.")
    local = RAIZ / ".local"
    local.mkdir(exist_ok=True)
    with TemporaryDirectory() as carpeta:
        raiz = Path(carpeta).resolve()
        preparar(raiz, fisica=True, revision_fisica=REVISION)
        archivos = sorted(p.relative_to(raiz) for p in raiz.rglob("*")
                          if p.is_file() and incluir(p.relative_to(raiz)))
        necesarios = {"manage.py", "Webb/wsgi.py", "FISICARM/models.py", "templates/base_nav_footer.html",
                      "static/radiologymodels-v1.js", "static/assets/css/radiologymodels-v1.css",
                      "BUSCADORRX/referencias.json"}
        if not necesarios.issubset({p.as_posix() for p in archivos}):
            raise ValueError("Faltan componentes de la aplicación o del diseño v1.")
        salida = Path(mkdtemp(prefix="candidato84-", dir=local))
        paquete = salida / "codigo.zip"
        with ZipFile(paquete, "x", ZIP_DEFLATED) as z:
            for ruta in archivos:
                z.writestr(ruta.as_posix(), (raiz / ruta).read_bytes())
        with ZipFile(paquete) as z:
            if z.testzip() or any(z.read(p.as_posix()) != (raiz / p).read_bytes() for p in archivos):
                raise ValueError("Contenido del paquete incorrecto.")
        with paquete.open("rb") as archivo:
            huella = hashlib.file_digest(archivo, "sha256").hexdigest()
        (salida / "SHA256.txt").write_text(huella + "  codigo.zip\n", encoding="ascii")
        print(len(archivos), "archivos verificados en", salida)


if __name__ == "__main__":
    generar()
