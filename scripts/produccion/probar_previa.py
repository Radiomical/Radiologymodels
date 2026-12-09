"""Solo dentro de Docker, con red desactivada y una raíz temporal."""
import os
from pathlib import Path
from previa import main, exigir

os.umask(0o077)
raiz = Path("/tmp/webpage_nueva")
for nombre in ("codigo/.local", "codigo/MediaPrivada", "publico/static"):
    (raiz / nombre).mkdir(parents=True)
archivos = {p: Path("/pruebas", p).read_text() for p in ("ajustes_previa.py", "datos_previa.py")}
paquete = Path("/lote/codigo.zip").read_bytes()
huella = "033ad8b4f3ab73d77e92085c84b17422fc57d11184c2fcadc7f359ff401ff5dc"

try:
    main(paquete[:-1], huella, archivos, docker=True)
except RuntimeError as error:
    exigir("SHA-256" in str(error), "Error ajeno a la integridad del ZIP.")
else:
    raise AssertionError("Se admitió un paquete truncado.")
main(paquete, huella, archivos, docker=True)
exigir(not list(raiz.glob("prueba-*")) and not (raiz / "previa.sock").exists(), "Quedaron temporales.")

# Una segunda ejecución ha de conservar el paquete. Una diferencia debe parar el proceso.
archivo = raiz / "codigo/manage.py"
antes = archivo.stat().st_ino
main(paquete, huella, archivos, docker=True)
exigir(archivo.stat().st_ino == antes, "Se reemplazó el código.")
archivo.write_text("Cambio sintético en el contenedor")
try:
    main(paquete, huella, archivos, docker=True)
except RuntimeError as error:
    exigir("contiene cambios" in str(error), "Error ajeno al cambio de contenido.")
else:
    raise AssertionError("El instalador aceptó la modificación.")
exigir(archivo.read_text() == "Cambio sintético en el contenedor", "Se sobrescribió un cambio.")
print("ZIP truncado, repetición, limpieza y conservación de cambios verificados.")
