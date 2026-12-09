from Webb.origen import EntradaConOrigen
from cgitb import strong
from os import link
from unicodedata import name
from django.db import models
from django.utils import timezone 
from django.contrib.auth.models import User 
from ckeditor.fields import RichTextField
from django.views.generic import ListView
# Create your models here.
#--------------------------- categorias telemando-----------------------------
class model_telemando(EntradaConOrigen):
    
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
    
    
    clinica= RichTextField(verbose_name="Cinica",default= "Gran variedad de síntomas", null=True, blank= True)
    signos= RichTextField(verbose_name="Signos", default= "Gran variedad de signos", null=True, blank= True)
    otrosaspectos= RichTextField(verbose_name="Peculiariedades",default= "No es muy importante", null=True, blank= True)
    peculiar= RichTextField(verbose_name="Otros aspectos",default= "No es muy importante", null=True, blank= True)
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)    
    preparacion= models.CharField(max_length=600, verbose_name="Preparacion",default= "No es muy importante", null=True, blank= True)
    informe= RichTextField( verbose_name="Informe",default= "-", null=True, blank= True)
    correr= RichTextField(verbose_name="Cuando correr",default= "Depende del contexto", null=True, blank= True)
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada patología Telemando"
        verbose_name_plural="entradas Patologías Telemando"
        ordering=['-created']

    def __str__(self):
          return self.title

 #---------------------------  intervencion----------------------------

class model_intervencion(EntradaConOrigen):
    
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
    video = models.FileField(upload_to="INTERVENCION", blank=True,null=True)
    video2 = models.FileField(upload_to="INTERVENCION", blank=True,null=True)
    
    
    clinica= RichTextField(verbose_name="Cinica",default= "Gran variedad de síntomas", null=True, blank= True )
    signos= RichTextField(verbose_name="Signos", default= "Gran variedad de signos", null=True, blank= True)
    peculiar= RichTextField(verbose_name="Peculiariedades",default= "No es muy importante", null=True, blank= True)
    otrosaspectos= RichTextField(verbose_name="Otros aspectos",default= "No es muy importante", null=True, blank= True)
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)    
    preparacion= models.CharField(max_length=600, verbose_name="Preparacion",default= "No es muy importante", null=True, blank= True)
    informe= RichTextField( verbose_name="Informe",default= "-", null=True, blank= True)
    correr= RichTextField(verbose_name="Cuando correr",default= "Depende del contexto", null=True, blank= True)
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name=" Entrada Patologia Intervención"
        verbose_name_plural=" Entradas Patologias Intervenciónes"
        ordering=['-created']

    def __str__(self):
          return self.title
#---------------------------  sesiones----------------------------
class model_sesiones(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="sesiones", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="sesiones", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="sesiones", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="sesiones", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    imagen5= models.ImageField(verbose_name="Imagen 5", upload_to="sesiones", null=True, blank= True)
    datosimagen5= models.CharField(max_length=500, verbose_name="Contenido imagen 5",default= "5")
    imagen6= models.ImageField(verbose_name="Imagen 6", upload_to="sesiones", null=True, blank= True)
    datosimagen6= models.CharField(max_length=500, verbose_name="Contenido imagen 6",default= "6")
    video = models.FileField(upload_to="sesiones", blank=True,null=True)
    video2 = models.FileField(upload_to="sesiones", blank=True,null=True)
    


    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante")
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)
    clinica= RichTextField(verbose_name="Clínica",default= "Gran variedad de síntomas" , null=True, blank= True)
    signos= RichTextField(verbose_name="Signos", default= "Gran variedad de signos", null=True, blank= True)
    peculiar= RichTextField(verbose_name="Peculariedades",default= "No es muy importante", null=True, blank= True)
    otrosaspectos= RichTextField(verbose_name="Otros modos",default= "No es muy importante", null=True, blank= True)    
    preparacion= models.CharField(max_length=600, verbose_name="Preparacion",default= "No es muy importante", null=True, blank= True)
    informe= RichTextField( verbose_name="Informe",default= "-", null=True, blank= True)
    correr= RichTextField(verbose_name="Cuando correr",default= "Depende del contexto", null=True, blank= True)
    pdf = models.FileField(upload_to='pdf',null=True, blank= True)
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")

    def __str__(self):
          return self.title
