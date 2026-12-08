from django.apps import AppConfig


class FisicarmConfig(AppConfig):
    """Identifica el paquete Python y su nombre legible dentro de Django."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'FISICARM'
    verbose_name = 'Física RM'
