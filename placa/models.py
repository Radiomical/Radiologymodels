from Webb.origen import EntradaConOrigen
from cgitb import strong
from os import link
from unicodedata import name
from django.db import models
from django.utils import timezone 
from django.contrib.auth.models import User 
from ckeditor.fields import RichTextField
from django.views.generic import ListView
from TC.models import *

# --------------------------- casos torax--------------------------------------------
class caso_placa(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="placa", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="placa", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="placa", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="placa", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    imagen5= models.ImageField(verbose_name="Imagen 5", upload_to="placa", null=True, blank= True)
    datosimagen5= models.CharField(max_length=500, verbose_name="Contenido imagen 5",default= "5")
    imagen6= models.ImageField(verbose_name="Imagen 6", upload_to="placa", null=True, blank= True)
    datosimagen6= models.CharField(max_length=500, verbose_name="Contenido imagen 6",default= "6")
    
    


    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante")
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante")
    clinica= RichTextField(verbose_name="Clínica",default= "Gran variedad de síntomas", null=True, blank= True )
    signos= RichTextField(verbose_name="Signos", default= "Gran variedad de signos", null=True, blank= True)
    preparacion= models.CharField(max_length=600, verbose_name="Protocolo",default= "No es muy importante", null=True, blank= True)
    consecutiva= RichTextField(verbose_name="Consecutivas",default= "No son necesarias", null=True, blank= True)
    informe= RichTextField( verbose_name="Informe",default= "-", null=True, blank= True)
    correr= RichTextField(verbose_name="Cuando correr",default= "Depende del contexto", null=True, blank= True)
    categories= models.ManyToManyField(tctorax, verbose_name="Categorías_TC",blank=True )
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada caso torax"
        verbose_name_plural="entradas caso torax"
        ordering=['-created']

    def __str__(self):
          return self.title
# --------------------------- casos abdomen--------------------------------------------
class caso_placa_abdomen(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="placa", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="placa", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="placa", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="placa", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    imagen5= models.ImageField(verbose_name="Imagen 5", upload_to="placa", null=True, blank= True)
    datosimagen5= models.CharField(max_length=500, verbose_name="Contenido imagen 5",default= "5")
    imagen6= models.ImageField(verbose_name="Imagen 6", upload_to="placa", null=True, blank= True)
    datosimagen6= models.CharField(max_length=500, verbose_name="Contenido imagen 6",default= "6")
    
    


    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante")
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante")
    clinica= RichTextField(verbose_name="Clínica",default= "Gran variedad de síntomas", null=True, blank= True )
    signos= RichTextField(verbose_name="Signos", default= "Gran variedad de signos", null=True, blank= True)
    preparacion= models.CharField(max_length=600, verbose_name="Protocolo",default= "No es muy importante", null=True, blank= True)
    consecutiva= RichTextField(verbose_name="Consecutivas",default= "No son necesarias", null=True, blank= True)
    informe= RichTextField( verbose_name="Informe",default= "-", null=True, blank= True)
    correr= RichTextField(verbose_name="Cuando correr",default= "Depende del contexto", null=True, blank= True)
    categories= models.ManyToManyField(tcabdomen, verbose_name="Categorías_tc",blank=True )
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada caso abdomen"
        verbose_name_plural="entradas caso abdomen"
        ordering=['-created']

    def __str__(self):
          return self.title
# --------------------------- casos musculo--------------------------------------------
class caso_placa_musculo(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="placa", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="placa", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="placa", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="placa", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    imagen5= models.ImageField(verbose_name="Imagen 5", upload_to="placa", null=True, blank= True)
    datosimagen5= models.CharField(max_length=500, verbose_name="Contenido imagen 5",default= "5")
    imagen6= models.ImageField(verbose_name="Imagen 6", upload_to="placa", null=True, blank= True)
    datosimagen6= models.CharField(max_length=500, verbose_name="Contenido imagen 6",default= "6")
    
    


    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante")
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante")
    clinica= RichTextField(verbose_name="Clínica",default= "Gran variedad de síntomas", null=True, blank= True )
    signos= RichTextField(verbose_name="Signos", default= "Gran variedad de signos", null=True, blank= True)
    preparacion= models.CharField(max_length=600, verbose_name="Protocolo",default= "No es muy importante", null=True, blank= True)
    consecutiva= RichTextField(verbose_name="Consecutivas",default= "No son necesarias", null=True, blank= True)
    informe= RichTextField( verbose_name="Informe",default= "-", null=True, blank= True)
    correr= RichTextField(verbose_name="Cuando correr",default= "Depende del contexto", null=True, blank= True)
    categories= models.ManyToManyField(tcotros, verbose_name="Categorías_TC",blank=True )
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada caso musculo"
        verbose_name_plural="entradas caso musculo"
        ordering=['-created']

    def __str__(self):
          return self.title
# --------------------------- tecnica--------------------------------------------
class tecnica(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="placa", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="placa", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="placa", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="placa", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    
    
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)
    title2= models.CharField(max_length=100, verbose_name="Título 2", null=True, blank= True)
    contenido2= RichTextField(verbose_name="Contenido 2",default= "Gran variedad de síntomas", null=True, blank= True )
    title3= models.CharField(max_length=100, verbose_name="Título 3", null=True, blank= True)
    contenido3= RichTextField(verbose_name="Contenido 3",default= "Gran variedad de síntomas", null=True, blank= True )
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)
    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía")


    
    class Meta:
        verbose_name="entrada tecnica y otros"
        verbose_name_plural="entradas tecnicas y otros"
        ordering=['-created']

    def __str__(self):
          return self.title
# --------------------------- signos placa--------------------------------------------

class signo_placa(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="placa", null=True, blank= True)
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="placa", null=True, blank= True)
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="placa", null=True, blank= True)
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="placa", null=True, blank= True)
    
    
    
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante")
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante")
    title2= models.CharField(max_length=100, verbose_name="Título 2", null=True, blank= True)
    contenido2= RichTextField(verbose_name="Contenido 2",default= "Gran variedad de síntomas" )



    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada signo"
        verbose_name_plural="entradas signos"
        ordering=['-created']

    def __str__(self):
          return self.title