import requests
from django.shortcuts import render
from django.http import HttpResponse
from AVANCE.models import entrada_IA, Herramienta_IA, Noticia_IA, Proyecto_IA, entrada_Neuro, Noticia_Neuro, Escrito_Pensamiento, Frase_Pensamiento 
from django.core.paginator import Paginator


def categoria_avance (request):


     return render (request, "categorias_avance.html")

# IA-----------------------------------------------------------------------------------

def IA_base (request):
     entradas_IA=entrada_IA.objects.all
     Noticias_IA=Noticia_IA.objects.all
     Herramientas_IA=Herramienta_IA.objects.all
     Proyectos_IA=Proyecto_IA.objects.all

     return render (request,  "IA_base.html", {"entradas_IA": entradas_IA, "Noticias_IA": Noticias_IA, "Herramientas_IA": Herramientas_IA, "Proyectos_IA": Proyectos_IA })

def IA_entrada (request,post_id ):
     contenidos= entrada_IA.objects.get(id=post_id)
    
     return render(request, "IA_comun.html", {'contenidos':contenidos, 'titulo': "Conceptos IA"})

def IA_proyecto (request,post_id ):
     contenidos= Proyecto_IA.objects.get(id=post_id)
    
     return render(request, "IA_comun.html", {'contenidos':contenidos, 'titulo': "Conceptos IA"})

def IA_noticia (request,post_id ):
     contenidos= Noticia_IA.objects.get(id=post_id)
    
     return render(request, "IA_comun.html", {'contenidos':contenidos, 'titulo': "Conceptos IA"})

def IA_herramienta (request,post_id ):
     contenidos= Herramienta_IA.objects.get(id=post_id)
    
     return render(request, "IA_comun.html", {'contenidos':contenidos, 'titulo': "Conceptos IA"})


# Neurociencia-----------------------------------------------------------------------------------


def Neuro_base (request):
     entradas_Neuro=entrada_Neuro.objects.all
     Noticias_Neuro=Noticia_Neuro.objects.all
 
     return render (request,  "Neuro_base.html", {"entradas_Neuro": entradas_Neuro, "Noticias_Neuro": Noticias_Neuro,  })

def Neuro_entrada (request,post_id ):
     contenidos= entrada_Neuro.objects.get(id=post_id)
    
     return render(request, "Neuro_comun.html", {'contenidos':contenidos, 'titulo': "Conceptos Neurociencia"})
def Neuro_noticia (request,post_id ):
     contenidos= Noticia_Neuro.objects.get(id=post_id)
    
     return render(request, "Neuro_comun.html", {'contenidos':contenidos, 'titulo': "Neurociencia"})



# Pensamientos-----------------------------------------------------------------------------------

def Pensamiento_base (request):
     escritos_Pensamientos=Escrito_Pensamiento.objects.all
     frases_Pensamientos=Frase_Pensamiento.objects.all
 
     return render (request,  "Pensamiento_base.html", {"escritos_Pensamientos": escritos_Pensamientos, "frases_Pensamientos": frases_Pensamientos,  })

def Escritos_Pensamiento (request,post_id ):
     contenidos= Escrito_Pensamiento.objects.get(id=post_id)
    
     return render(request, "Pensamiento_comun.html", {'contenidos':contenidos, 'titulo': "Escritos"})

def Frases_Pensamiento (request,post_id ):
     contenidos= Frase_Pensamiento.objects.get(id=post_id)
    
     return render(request, "Pensamiento_comun.html", {'contenidos':contenidos, 'titulo': "Pensamientos"})