from Webb.origen import EntradaConOrigen
from django.db import models
from cgitb import strong
from os import link
from unicodedata import name
from django.db import models
from django.utils import timezone 
from ckeditor.fields import RichTextField
from django.views.generic import ListView

# Create your models here.
class entrada_IA(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    imagen= models.ImageField(verbose_name="Imagen_entrada", upload_to="AVANCE", null=True, blank= True)
    imagen_2= models.ImageField(verbose_name="Imagen_entrada", upload_to="AVANCE", null=True, blank= True)
    imagen_3= models.ImageField(verbose_name="Imagen_entrada", upload_to="AVANCE", null=True, blank= True)
     
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)
 
    
    Texto= RichTextField(verbose_name="Texto",default= "Texto" )
    Texto1= RichTextField(verbose_name="Texto 1",default= "Texto1" )
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)    
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)
    archivo_pdf = models.FileField(upload_to='pdfs/', default= "pdffrase", null=True, blank= True)

    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entradas IA"
        verbose_name_plural="entradas IA"
        ordering=['-created']

    def __str__(self):
          return self.title
    

class Herramienta_IA(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    description= models.CharField(max_length=150, verbose_name="Descripción", default= "Descrúbelo")
    imagen= models.ImageField(verbose_name="Imagen_Herramienta", upload_to="AVANCE", null=True, blank= True)
    imagen_2= models.ImageField(verbose_name="Imagen_Herramienta", upload_to="AVANCE", null=True, blank= True)
    imagen_3= models.ImageField(verbose_name="Imagen_Herramienta", upload_to="AVANCE", null=True, blank= True)    
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)
 
    
    Texto= RichTextField(verbose_name="Texto",default= "Gran variedad de síntomas" )
    Texto1= RichTextField(verbose_name="Texto 1",default= "Texto1" )
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)    
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)
    archivo_pdf = models.FileField(upload_to='pdfs/', default= "pdffrase", null=True, blank= True)


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="Herramientas IA"
        verbose_name_plural="Herramientas IA"
        ordering=['-created']

    def __str__(self):
          return self.title    
    
class Noticia_IA(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    description= models.CharField(max_length=150, verbose_name="Descripción", default= "Descrúbelo")
    imagen= models.ImageField(verbose_name="Imagen_Noticia", upload_to="AVANCE", null=True, blank= True)
    imagen_2= models.ImageField(verbose_name="Imagen_Noticia", upload_to="AVANCE", null=True, blank= True)
    imagen_3= models.ImageField(verbose_name="Imagen_Noticia", upload_to="AVANCE", null=True, blank= True)
     
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)
 
    
    Texto= RichTextField(verbose_name="Texto",default= "Gran variedad de síntomas" )
    Texto1= RichTextField(verbose_name="Texto 1",default= "Texto1" )
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)    
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)
    archivo_pdf = models.FileField(upload_to='pdfs/', default= "pdffrase", null=True, blank= True)

    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="Noticias IA"
        verbose_name_plural="Noticias IA"
        ordering=['-created']

    def __str__(self):
          return self.title      
    
 
class Proyecto_IA(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
     
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)
    imagen= models.ImageField(verbose_name="Imagen_proyecto", upload_to="AVANCE", null=True, blank= True)
    imagen_2= models.ImageField(verbose_name="Imagen_proyecto", upload_to="AVANCE", null=True, blank= True)
    imagen_3= models.ImageField(verbose_name="Imagen_proyecto", upload_to="AVANCE", null=True, blank= True)
 
    
    Texto= RichTextField(verbose_name="Texto",default= "Gran variedad de síntomas" )
    Texto1= RichTextField(verbose_name="Texto 1",default= "Texto1" )
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)    
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)
    archivo_pdf = models.FileField(upload_to='pdfs/', default= "pdffrase", null=True, blank= True)

    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="Proyecto_IA"
        verbose_name_plural="Proyecto_IA"
        ordering=['-created']

    def __str__(self):
          return self.title       

#------------------------------------------------------- PENSAMIENTOS-------------------------------------------------------
class Escrito_Pensamiento(EntradaConOrigen):

    title= models.CharField(max_length=100, verbose_name="Título")
    imagen= models.ImageField(verbose_name="imgescrito1", upload_to="AVANCE", null=True, blank= True)
    imagen_2= models.ImageField(verbose_name="imgescrito2", upload_to="AVANCE", null=True, blank= True)
    imagen_3= models.ImageField(verbose_name="igmescrito3", upload_to="AVANCE", null=True, blank= True)
    
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    
    Texto= RichTextField(verbose_name="Texto",default= "Texto" )
    Texto1= RichTextField(verbose_name="Texto 1",default= "Texto1" )
    archivo_pdf = models.FileField(upload_to='pdfs/', default= "pdffrase")
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)    
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)
    archivo_pdf = models.FileField(upload_to='pdfs/', default= "pdffrase", null=True, blank= True)

    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="Escritos_Pensamiento"
        verbose_name_plural="Escritos_Pensamiento"
        ordering=['-created']

    def __str__(self):
        return self.title
    
class Frase_Pensamiento(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    description= models.CharField(max_length=150, verbose_name="Descripción", default= "Descrúbelo")
    imagen= models.ImageField(verbose_name="imgfrase1", upload_to="AVANCE", null=True, blank= True)
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)
    Texto= RichTextField(verbose_name="Texto", default= "Texto" )
    
    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="Frases_Pensamiento  "
        verbose_name_plural="Frases_Pensamiento "
        ordering=['-created']

    def __str__(self):
          return self.title      
#----------------------------------------------------NEUROCIENCIA-------------------------------------------------------
class entrada_Neuro(EntradaConOrigen):

    title= models.CharField(max_length=100, verbose_name="Título")
    imagen= models.ImageField(verbose_name="entrada_Neuro", upload_to="AVANCE", null=True, blank= True)
    imagen_2= models.ImageField(verbose_name="entrada_Neuro", upload_to="AVANCE", null=True, blank= True)
    imagen_3= models.ImageField(verbose_name="entrada_Neuro", upload_to="AVANCE", null=True, blank= True)
    
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    
    Texto= RichTextField(verbose_name="Texto",default= "Texto" )
    Texto1= RichTextField(verbose_name="Texto 1",default= "Texto1" )
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)    
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)
    archivo_pdf = models.FileField(upload_to='pdfs/', default= "pdffrase",  null=True, blank= True)

    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada_Neuro"
        verbose_name_plural="entrada_Neuro"
        ordering=['-created']

    def __str__(self):
        return self.title
    
class Noticia_Neuro(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    description= models.CharField(max_length=150, verbose_name="Descripción", default= "Descrúbelo")
    imagen= models.ImageField(verbose_name="Noticia_Neuro", upload_to="AVANCE", null=True, blank= True)
    imagen_2= models.ImageField(verbose_name="Noticia_Neuro", upload_to="AVANCE", null=True, blank= True)
    imagen_3= models.ImageField(verbose_name="Noticia_Neuro", upload_to="AVANCE", null=True, blank= True)
     
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)
 
    
    Texto= RichTextField(verbose_name="Texto",default= "Texto" )
    Texto1= RichTextField(verbose_name="Texto 1",default= "Texto1" )
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)    
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)
    archivo_pdf = models.FileField(upload_to='pdfs/', default= "pdffrase",  null=True, blank= True)

    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="Noticia_Neuro  "
        verbose_name_plural="Noticia_Neuro "
        ordering=['-created']

    def __str__(self):
          return self.title      