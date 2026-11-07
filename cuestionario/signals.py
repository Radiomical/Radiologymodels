from django.db.models.signals import post_save
from django.dispatch import receiver

 
 
from django.conf import settings
from .models import  Resultadosbusquedas, Categoriaresultadosbusqueda
 

@receiver(post_save, sender=Resultadosbusquedas)
def create_categoriaresultadosbusqueda(sender, instance, created, **kwargs):
    if created:
        Categoriaresultadosbusqueda.objects.create(
            categories=instance,  # Asignar la instancia de Resultadosbusquedas al campo categories
            title=instance.title,
            subtitulo=instance.subtitulo,
            imagen1=instance.imagen1
        )
