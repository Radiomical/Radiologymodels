from Webb.origen import EntradaConOrigen
from cgitb import strong
from os import link
from unicodedata import name
from django.db import models
from django.utils import timezone 
from django.contrib.auth.models import User 
from ckeditor.fields import RichTextField
from django.views.generic import ListView

# ---------------------------------------------------------medicina otros aspectos------------------------------
class medicina(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="blog", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="blog", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="blog", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="blog", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    
    
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante")
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante")
    title2= models.CharField(max_length=100, verbose_name="Título 2", null=True, blank= True)
    contenido2= RichTextField(verbose_name="Contenido 2",default= "Gran variedad de síntomas", null=True, blank= True )
    title3= models.CharField(max_length=100, verbose_name="Título 3", null=True, blank= True)
    contenido3= RichTextField(verbose_name="Contenido 3",default= "Gran variedad de síntomas", null=True, blank= True )
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)
    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía")


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada MISCELANEA"
        verbose_name_plural="entradas MISCELANEAS"
        ordering=['-created']

    def __str__(self):
          return self.title
# ---------------------------------------------------------medicina anatomia------------------------------
class medicina_anatomia(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="blog", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="blog", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="blog", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="blog", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    
    
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante")
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante")
    title2= models.CharField(max_length=100, verbose_name="Título 2", null=True, blank= True)
    contenido2= RichTextField(verbose_name="Contenido 2",default= "Gran variedad de síntomas", null=True, blank= True )
    title3= models.CharField(max_length=100, verbose_name="Título 3", null=True, blank= True)
    contenido3= RichTextField(verbose_name="Contenido 3",default= "Gran variedad de síntomas", null=True, blank= True )
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)
    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía")


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada  ANATOMIA"
        verbose_name_plural="entradas ANATOMIAS"
        ordering=['-created']

    def __str__(self):
          return self.title
