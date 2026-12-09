"""Generar un paquete local para revisión, sin conectar con el destino."""

from zipfile import LargeZipFile

from django.core.management.base import BaseCommand, CommandError
from PIL import Image

from ...transferencia.exportador import exportar


class Command(BaseCommand):
    help = "Exporta capítulos de Física RM a .local/transferencias/ mediante sus ID locales."

    def add_arguments(self, parser):
        parser.add_argument("--capitulos", type=int, nargs="+", required=True, metavar="ID",
                            help="ID de cada capítulo en el administrador de origen, no su posición.")

    def handle(self, *args, **options):
        try:
            ruta, manifiesto = exportar(options["capitulos"])
        except (ValueError, OSError, SyntaxError, LargeZipFile, Image.DecompressionBombError) as error:
            raise CommandError(f"No se generó el paquete. {error}") from error

        for grupo, registros in manifiesto["registros"].items():
            self.stdout.write(f"{grupo}: {len(registros)}")
        figuras = sum(f["ruta"].startswith("imagenes/") for f in manifiesto["archivos"])
        self.stdout.write(f"Imágenes únicas: {figuras}")
        self.stdout.write(self.style.SUCCESS(f"Paquete privado: {ruta}"))
