from django.shortcuts import render, get_object_or_404
from django.urls import path, resolve
from django.core.paginator import Paginator
import random
from .models import rmabdomen,   rmtorax,   rmneuro,   rmotros,   fisicarm,   novedadesrm,  casorm, signosrm   
from django.contrib.contenttypes.models import ContentType
# Create your views here.
    #--------------------------- categorias patologia abdomen-----------------------------
def blog_abdomenrm (request,post_id):
    posts= rmabdomen.objects.get(id=post_id)
    n= posts.categories.all()    
    current_url= request.resolver_match.view_name 
    c=rmabdomen.objects.all()
    urls_relacionados = list()
    for entradas in n:
            content_type = ContentType.objects.get_for_model(entradas)
            urls_relacionados.append(
                {
                    'id': entradas.id,
                    'url': '{}:{}'.format(content_type.app_label, content_type.model),
                    'title': entradas.title
                }
            )  

    
    return render (request, "entrada_rm.html", {'posts':posts, 'cate':c, 'base_url': current_url, 'titulo': "RM ABDOMEN"})
    
 
    #--------------------------- categorias patologia doppler-----------------------------
def blog_rmtorax (request,post_id):
    posts= rmtorax.objects.get(id=post_id)
    n= posts.categories.all()
    current_url= request.resolver_match.view_name
    c=rmtorax.objects.all()
    urls_relacionados = list()
    for entradas in n:
            content_type = ContentType.objects.get_for_model(entradas)
            urls_relacionados.append(
                {
                    'id': entradas.id,
                    'url': '{}:{}'.format(content_type.app_label, content_type.model),
                    'title': entradas.title
                }
            )
  

    return render (request, "entrada_rm.html", {'posts':posts, 'cate':c, 'base_url': current_url, 'titulo': "RM TORAX"})
    
 

    #--------------------------- categorias patologia neuro----------------------------
def blog_rmneuro (request,post_id):
    posts= rmneuro.objects.get(id=post_id)
    n= posts.categories.all()
    current_url= request.resolver_match.view_name
    c=rmneuro.objects.all()
    urls_relacionados = list()
    for entradas in n:
            content_type = ContentType.objects.get_for_model(entradas)
            urls_relacionados.append(
                {
                    'id': entradas.id,
                    'url': '{}:{}'.format(content_type.app_label, content_type.model),
                    'title': entradas.title
                }
            )
  
    
    return render (request, "entrada_rm.html", {'posts':posts, 'cate':c, 'base_url': current_url, 'titulo': "RM NEURO"})
    
 
    #--------------------------- categorias patologia otros-----------------------------
def blog_rmotros(request,post_id):
    posts= rmotros.objects.get(id=post_id)
    n= posts.categories.all()
    current_url= request.resolver_match.view_name
    c=rmotros.objects.all()
    urls_relacionados = list()
    for entradas in n:
            content_type = ContentType.objects.get_for_model(entradas)
            urls_relacionados.append(
                {
                    'id': entradas.id,
                    'url': '{}:{}'.format(content_type.app_label, content_type.model),
                    'title': entradas.title
                }
            ) 


    return render (request, "entrada_rm.html", {'posts':posts, 'cate':c, 'base_url': current_url,'titulo': "RM OTROS"})
    

    #---------------------------fisica y maquinaria-----------------------------
def entrada_fisicarm (request,post_id):
    posts= fisicarm.objects.get(id=post_id)
    n= fisicarm.objects.all()
    current_url= request.resolver_match.view_name 

    return render (request, "entrada_tc.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "RM FÍSICA"})
    
 

    #----------------------------------casos--------------------------------------------------#
def entrada_casorm (request,post_id):
    posts= casorm.objects.get(id=post_id)
    n= casorm.objects.all()
    current_url= request.resolver_match.view_name 

    return render (request, "entrada_rm.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "RM CASOS INTERESANTES"})
    
 
    #---------------------------novedades-----------------------------
def entrada_novedadesrm (request,post_id):
    posts= novedadesrm.objects.get(id=post_id)
    n= novedadesrm.objects.all()
    current_url= request.resolver_match.view_name 

    return render (request, "entrada_rm.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "RM NOVEDADES"})
    
 
#----------------------------------signos--------------------------------------------------#

def entrada_signosrm (request,post_id):
    posts= signosrm.objects.get(id=post_id)
    n= signosrm.objects.all()
    current_url= request.resolver_match.view_name 


    return render (request, "entrada_rm.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "RM SIGNOS"})
    
 