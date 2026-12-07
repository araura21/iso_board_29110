"""python manage.py importar_contenido [rutas...] — carga los YAML de contenido/ (HU-08)."""
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.catalogo.servicios.importador import ErrorDeContenido, importar


class Command(BaseCommand):
    help = "Importa normas, apartados e ítems desde archivos YAML. Se puede ejecutar varias veces."

    def add_arguments(self, parser):
        parser.add_argument("rutas", nargs="*", help="Archivos o carpetas YAML (por defecto, contenido/)")

    def handle(self, *args, rutas, **opciones):
        try:
            normas, avisos = importar(rutas or [settings.BASE_DIR.parent / "contenido"])
        except ErrorDeContenido as error:
            raise CommandError(f"No se importó nada:\n{error}")
        for norma in normas:
            self.stdout.write(f"  {norma.codigo}: {norma.apartados.count()} apartados")
        for aviso in avisos:
            self.stdout.write(self.style.WARNING(f"  Aviso: {aviso}"))
        self.stdout.write(self.style.SUCCESS(f"Importadas {len(normas)} normas."))
