from Webb.origen import EntradaConOrigen
from cgitb import strong
from http.client import LineTooLong
from os import link
from unicodedata import name
from django.db import models
from django.utils import timezone 
from django.contrib.auth.models import User 
from ckeditor.fields import RichTextField
from django.views.generic import ListView




# Create your models here.
#--------------------------- categorias patologia abdomen-----------------------------
class tcabdomen(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="TC", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="TC", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="TC", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="TC", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    video = models.FileField(upload_to="TC", blank=True,null=True)
    video2 = models.FileField(upload_to="TC", blank=True,null=True)
    
    clinica= RichTextField(verbose_name="Clinica",default= "Gran variedad de síntomas", null=True, blank= True )
    signos= RichTextField(verbose_name="Signos", default= "Gran variedad de signos", null=True, blank= True)
    otrosaspectos= RichTextField(verbose_name="otrosaspectos",default= "No es muy importante", null=True, blank= True)
    peculiar= RichTextField(verbose_name="peculiar",default= "No es muy importante", null=True, blank= True)
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)    
    preparacion= models.CharField(max_length=600, verbose_name="Preparacion",default= "No es muy importante", null=True, blank= True)
    informe= RichTextField( verbose_name="Informe",default= "-", null=True, blank= True)
    correr= RichTextField(verbose_name="Cuando correr",default= "Depende del contexto", null=True, blank= True)
    link_eco= models.URLField( null=True, blank= True, verbose_name= "ECO_ABDOMEN" )
    link_placa= models.URLField( null=True, blank= True, verbose_name= "PLACA_ABDOMEN")
    link_rm= models.URLField( null=True, blank= True, verbose_name= "RM_ABDOMEN")
    
    

    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada patología abdomen"
        verbose_name_plural="entradas Patologías abdomen"
        ordering=['-created']

    def __str__(self):
          return self.title

 #---------------------------  patologia torax-----------------------------

class tctorax(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="TC", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="TC", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="TC", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="TC", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    video = models.FileField(upload_to="TC", blank=True,null=True)    
    video2 = models.FileField(upload_to="TC", blank=True,null=True)
    
    clinica= RichTextField(verbose_name="Clinica",default= "Gran variedad de síntomas", null=True, blank= True )
    signos= RichTextField(verbose_name="Signos", default= "Gran variedad de signos", null=True, blank= True)
    peculiar= RichTextField(verbose_name="Peculiariedades",default= "No es muy importante", null=True, blank= True)
    otrosaspectos= RichTextField(verbose_name="Otros aspectos",default= "No es muy importante", null=True, blank= True)
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)    
    preparacion= models.CharField(max_length=600, verbose_name="Preparacion",default= "No es muy importante", null=True, blank= True)
    informe= RichTextField( verbose_name="Informe",default= "-", null=True, blank= True)
    correr= RichTextField(verbose_name="Cuando correr",default= "Depende del contexto", null=True, blank= True)
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)
    link_eco= models.URLField( null=True, blank= True, verbose_name= "ECO_TORAX")
    link_placa= models.URLField( null=True, blank= True, verbose_name= "PLACA_TORAX")
    link_rm= models.URLField( null=True, blank= True, verbose_name= "RM_ABDOMEN")



    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name=" Entrada Patologia Tórax"
        verbose_name_plural=" Entradas Patologias Tórax"
        ordering=['-created']

    def __str__(self):
          return self.title


#---------------------------  patologia neuro----------------------------
class tcneuro(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="TC", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="TC", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="TC", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="TC", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    video = models.FileField(upload_to="TC", blank=True,null=True)
    video2 = models.FileField(upload_to="TC", blank=True,null=True)
    
    clinica= RichTextField(verbose_name="Clinica",default= "Gran variedad de síntomas", null=True, blank= True )
    signos= RichTextField(verbose_name="Signos", default= "Gran variedad de signos", null=True, blank= True)
    peculiar= RichTextField(verbose_name="Peculiariedades",default= "No es muy importante", null=True, blank= True)
    otrosaspectos= RichTextField(verbose_name="Otros aspectos",default= "No es muy importante", null=True, blank= True)
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)    
    preparacion= models.CharField(max_length=600, verbose_name="Preparacion",default= "No es muy importante", null=True, blank= True)
    informe= RichTextField( verbose_name="Informe",default= "-", null=True, blank= True)
    correr= RichTextField(verbose_name="Cuando correr",default= "Depende del contexto", null=True, blank= True)
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)
    link_rm= models.URLField( null=True, blank= True, verbose_name= "RM_ABDOMEN")


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada patología Neuro"
        verbose_name_plural="entradas Patologías Neuro"
        ordering=['-created']

    def __str__(self):
          return self.title


#----------------------------------patologia otros--------------------------------------------------
class tcotros(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="TC", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="TC", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="TC", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="TC", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    video = models.FileField(upload_to="TC", blank=True,null=True)
    video2 = models.FileField(upload_to="TC", blank=True,null=True)
    
    clinica= RichTextField(verbose_name="Clinica",default= "Gran variedad de síntomas", null=True, blank= True )
    signos= RichTextField(verbose_name="Signos", default= "Gran variedad de signos", null=True, blank= True)
    peculiar= RichTextField(verbose_name="Peculiariedades",default= "No es muy importante", null=True, blank= True)
    otrosaspectos= RichTextField(verbose_name="Otros aspectos",default= "No es muy importante", null=True, blank= True)
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)    
    preparacion= models.CharField(max_length=600, verbose_name="Preparacion",default= "No es muy importante", null=True, blank= True)
    informe= RichTextField( verbose_name="Informe",default= "-", null=True, blank= True)
    correr= RichTextField(verbose_name="Cuando correr",default= "Depende del contexto", null=True, blank= True)
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)
    link_eco= models.URLField( null=True, blank= True, verbose_name= "ECO_OTROS")
    link_placa= models.URLField( null=True, blank= True, verbose_name= "PLACA_OTROS")
    link_rm= models.URLField( null=True, blank= True, verbose_name= "RM_ABDOMEN")



    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada patología Otros"
        verbose_name_plural="entradas Patologías Otros"
        ordering=['-created']

    def __str__(self):
          return self.title



#----------------------------------novedades--------------------------------------------------

class novedadestc(models.Model):

    title= models.CharField(max_length=100, verbose_name="Título", default= "título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)


    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="TC", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="TC", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="TC", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="TC", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    video = models.FileField(upload_to="TC", blank=True,null=True)


    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)
    title2= models.CharField(max_length=100, verbose_name="Título 2", null=True, blank= True)
    contenido2= RichTextField(verbose_name="Contenido 2",default= "Gran variedad de síntomas", null=True, blank= True )
    title3= models.CharField(max_length=100, verbose_name="Título 3", null=True, blank= True)
    contenido3= RichTextField(verbose_name="Contenido 3",default= "Gran variedad de síntomas", null=True, blank= True )
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)
    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="Entrada Novedad"
        verbose_name_plural="Entradas Novedades"
        ordering=['-created']

    def __str__(self):
          return self.title


#----------------------------------Física--------------------------------------------------#

class fisicatc(models.Model):
    # Las importaciones sin procedencia conocida también quedan protegidas.
    editor_origen = models.CharField(
        "Origen", max_length=20, editable=False, default="historico",
        choices=[("historico", "Histórico"), ("tiptap", "Tiptap")],
    )
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="TC", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="TC", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="TC", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="TC", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    video = models.FileField(upload_to="TC", blank=True,null=True)
    
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)
    title2= models.CharField(max_length=100, verbose_name="Título 2", null=True, blank= True)
    contenido2= RichTextField(verbose_name="Contenido 2",default= "Gran variedad de síntomas", null=True, blank= True )
    title3= models.CharField(max_length=100, verbose_name="Título 3", null=True, blank= True)
    contenido3= RichTextField(verbose_name="Contenido 3",default= "Gran variedad de síntomas", null=True, blank= True )
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)
    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada fisica"
        verbose_name_plural="entradas fisicas"
        ordering=['-created']

    def __str__(self):
          return self.title



class RespaldoFisicaTC(models.Model):
    """Instantánea privada previa a cada operación. No se registra en Admin."""
    entrada = models.ForeignKey(fisicatc, null=True, on_delete=models.SET_NULL)
    creado = models.DateTimeField(auto_now_add=True)
    operacion = models.CharField(max_length=12)
    datos = models.JSONField()
    huella = models.CharField(max_length=64)

    class Meta:
        default_permissions = ()


#----------------------------------casos--------------------------------------------------#
class casotc(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="TC", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="TC", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="TC", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="TC", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    imagen5= models.ImageField(verbose_name="Imagen 5", upload_to="TC", null=True, blank= True)
    datosimagen5= models.CharField(max_length=500, verbose_name="Contenido imagen 5",default= "5")
    imagen6= models.ImageField(verbose_name="Imagen 6", upload_to="TC", null=True, blank= True)
    datosimagen6= models.CharField(max_length=500, verbose_name="Contenido imagen 6",default= "6")
    video = models.FileField(upload_to="TC", blank=True,null=True)
    video2 = models.FileField(upload_to="TC", blank=True,null=True)
    


    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante")
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)
    clinica= RichTextField(verbose_name="Clínica",default= "Gran variedad de síntomas" , null=True, blank= True)
    signos= RichTextField(verbose_name="Signos", default= "Gran variedad de signos", null=True, blank= True)
    peculiar= RichTextField(verbose_name="Peculariedades",default= "No es muy importante", null=True, blank= True)
    otrosaspectos= RichTextField(verbose_name="Otros modos",default= "No es muy importante", null=True, blank= True)    
    preparacion= models.CharField(max_length=600, verbose_name="Preparacion",default= "No es muy importante", null=True, blank= True)
    informe= RichTextField( verbose_name="Informe",default= "-", null=True, blank= True)
    correr= RichTextField(verbose_name="Cuando correr",default= "Depende del contexto", null=True, blank= True)
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada caso interesante"
        verbose_name_plural="entradas casos interesantes"
        ordering=['-created']

    def __str__(self):
          return self.title




#---------------------------------signos--------------------------------------------------#




class signostc(EntradaConOrigen):
    
    title= models.CharField(max_length=100, verbose_name="Título")
    subtitulo= models.CharField(max_length=400, verbose_name="Subtítulo", default= "Subtítulo")

    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)

    imagen1= models.ImageField(verbose_name="Imagen 1", upload_to="TC", null=True, blank= True)
    datosimagen1= models.CharField(max_length=500, verbose_name="Contenido imagen 1",default= "1")
    imagen2= models.ImageField(verbose_name="Imagen 2 ", upload_to="TC", null=True, blank= True)
    datosimagen2= models.CharField(max_length=500, verbose_name="Contenido imagen 2",default= "2")
    imagen3= models.ImageField(verbose_name="Imagen 3", upload_to="TC", null=True, blank= True)
    datosimagen3= models.CharField(max_length=500, verbose_name="Contenido imagen 3",default= "3")
    imagen4= models.ImageField(verbose_name="Imagen 4", upload_to="TC", null=True, blank= True)
    datosimagen4= models.CharField(max_length=500, verbose_name="Contenido imagen 4",default= "4")
    video = models.FileField(upload_to="TC", blank=True,null=True)
    
    autor= models.CharField(max_length=600, verbose_name="Autor",default= "No es muy importante", null=True, blank= True)
    explicaautor= models.CharField(max_length=600, verbose_name="Autor explica",default= "No es muy importante", null=True, blank= True)
    title2= models.CharField(max_length=100, verbose_name="Título 2", null=True, blank= True)
    contenido2= RichTextField(verbose_name="Contenido 2",default= "Gran variedad de síntomas", null=True, blank= True )
    title3= models.CharField(max_length=100, verbose_name="Título 3", null=True, blank= True)
    contenido3= RichTextField(verbose_name="Contenido 3",default= "Gran variedad de síntomas", null=True, blank= True )
    published= models.DateTimeField(verbose_name="Fecha de publicación", default=timezone.now)
    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    bibliografia=models.CharField(max_length=600, verbose_name="bibliografia", default= "Gran variedad de bibliografía", null=True, blank= True)


    created= models.DateTimeField(auto_now_add=True,verbose_name="Fecha de creación")
    updated= models.DateTimeField(auto_now=True,verbose_name="Fecha de edición")
    
    class Meta:
        verbose_name="entrada signo"
        verbose_name_plural="entradas signos"
        ordering=['-created']

    def __str__(self):
          return self.title

