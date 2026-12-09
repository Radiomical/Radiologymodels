"""Adaptador exclusivo de la réplica para las importaciones de las migraciones antiguas."""
from django.db import models


class RichTextField(models.TextField):
    """La columna original es texto. No se distribuye ningún widget ni script de CKEditor."""
