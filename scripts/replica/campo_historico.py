"""Campo de texto para las migraciones antiguas en la réplica y la candidata sin CKEditor."""
from django.db import models


class RichTextField(models.TextField):
    """La columna original es texto. No se distribuye ningún widget ni script de CKEditor."""
