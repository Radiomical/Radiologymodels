"""Simular el paquete o aplicar exactamente la revisión indicada."""

from pathlib import Path
from zipfile import BadZipFile

from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError, connection
from PIL import Image

from ...transferencia.aplicacion import aplicar
from ...transferencia.lector import cargar
from ...transferencia.simulacion import revisar


class Command(BaseCommand):
    help = "Simula la transferencia o aplica una revisión sin conflictos."

    def add_arguments(self, parser):
        parser.add_argument("paquete", type=Path)
        modo = parser.add_mutually_exclusive_group(required=True)
        modo.add_argument("--simular", action="store_true", help="Mostrar diferencias sin escribir.")
        modo.add_argument("--aplicar", action="store_true", help="Aplicar el informe revisado.")
        parser.add_argument("--revision", help="Código SHA-256 mostrado por la simulación.")
        parser.add_argument("--detalle", action="store_true", help="Mostrar también UUID de altas y coincidencias.")

    def handle(self, *args, **options):
        # Abrir SQLite con una ruta inexistente podría crear una base vacía.
        nombre = str(connection.settings_dict["NAME"])
        if (connection.vendor == "sqlite" and nombre != ":memory:" and not nombre.startswith("file:")
                and not Path(nombre).is_file()):
            raise CommandError("No existe la base SQLite de destino.")
        if options["simular"] and options["revision"]:
            raise CommandError("--revision solo corresponde a --aplicar.")
        try:
            if options["aplicar"]:
                respaldo = aplicar(options["paquete"], options["revision"])
                if respaldo:
                    self.stdout.write(f"Importación confirmada. Respaldo privado: {respaldo}")
                else:
                    self.stdout.write("El paquete ya estaba confirmado. Sin cambios.")
                return
            revision = revisar(cargar(options["paquete"]))
        except (BadZipFile, OSError, ValueError, SyntaxError, RecursionError,
                DatabaseError, Image.DecompressionBombError) as error:
            raise CommandError(f"No se completó la operación. {error}") from error

        self.stdout.write("Simulación de Física RM · sin escrituras")
        for grupo, estados in revision.informe.items():
            resumen = " | ".join(f"{nombre}: {len(filas)}" for nombre, filas in estados.items())
            self.stdout.write(f"{grupo} | {resumen}")
            for estado, filas in estados.items():
                if options["detalle"] or estado in ("cambios", "conflictos"):
                    for uid, motivo in filas:
                        self.stdout.write(f"  {estado} · {uid} {motivo}".rstrip())
        for aviso in revision.avisos:
            self.stdout.write(self.style.WARNING(aviso))
        if revision.conflictos:
            raise CommandError(f"Se requiere revisión. Conflictos: {revision.conflictos}. No se modificó el destino.")
        if revision.historial:
            self.stdout.write(f"Revisión: {revision.codigo}")
        else:
            self.stdout.write("Solo simulación. Falta la migración 0009 en el destino.")
        self.stdout.write("Simulación terminada. No se modificó el destino.")
