from django.apps import AppConfig


class CuestionarioConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cuestionario'
    
class CuestionarioConfig(CuestionarioConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cuestionario'

    def ready(self):
        import cuestionario.signals