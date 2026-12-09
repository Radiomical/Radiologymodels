"""Vista previa obligatoria. No existe un modo de aplicación en la fase 6.3."""

from pathlib import Path
from zipfile import BadZipFile

from django.core.management.base import BaseCommand, CommandError
from django.db import connection
from PIL import Image

from ...transferencia.simulacion import simular


class Command(BaseCommand):
    help = "Compara un ZIP editorial con el destino sin extraer archivos ni guardar cambios."

    def add_arguments(self, parser):
        parser.add_argument("paquete", type=Path)
        parser.add_argument("--simular", action="store_true", required=True,
                            help="Validar y mostrar diferencias sin escribir.")
        parser.add_argument("--detalle", action="store_true", help="Mostrar también UUID de altas y coincidencias.")

    def handle(self, *args, **options):
        # Abrir SQLite con una ruta inexistente podría crear una base vacía.
        nombre = str(connection.settings_dict["NAME"])
        if (connection.vendor == "sqlite" and nombre != ":memory:" and not nombre.startswith("file:")
                and not Path(nombre).is_file()):
            raise CommandError("No existe la base SQLite de destino.")
        try:
            informe, avisos = simular(options["paquete"])
        except (BadZipFile, OSError, ValueError, SyntaxError, RecursionError,
                Image.DecompressionBombError) as error:
            raise CommandError(f"Simulación cancelada. {error}") from error

        self.stdout.write("Simulación de Física RM · sin escrituras")
        conflictos = 0
        for grupo, estados in informe.items():
            resumen = " | ".join(f"{nombre}: {len(filas)}" for nombre, filas in estados.items())
            self.stdout.write(f"{grupo} | {resumen}")
            conflictos += len(estados["conflictos"])
            for estado, filas in estados.items():
                if options["detalle"] or estado in ("cambios", "conflictos"):
                    for uid, motivo in filas:
                        self.stdout.write(f"  {estado} · {uid} {motivo}".rstrip())
        for aviso in avisos:
            self.stdout.write(self.style.WARNING(aviso))
        if conflictos:
            raise CommandError(f"Se requiere revisión. Conflictos: {conflictos}. No se modificó el destino.")
        self.stdout.write("Simulación terminada. No se modificó el destino.")
