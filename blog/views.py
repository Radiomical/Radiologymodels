from django.shortcuts import render, get_object_or_404
from django.urls import path, resolve
from .models import  Post, caso, fisica, musculo, otros, pediatria
from django.core.paginator import Paginator
from django.contrib.contenttypes.models import ContentType


# Create your views here.
# 2 vistas. Una para la entrada y otra para las categorias
#def blog (request):
    #posts= Post.objects.all()
    #return render (request, "blog.html", {'posts':posts})
    #--------------------------- categorias patologia abdomen-----------------------------
def blog (request,post_id):
    posts= Post.objects.get(id=post_id)
    c=Post.objects.all()
    n= posts.categories.all() 
    current_url= request.resolver_match.view_name 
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
    #ruta= path('ecografia/patologia/abdomen/<int:post_id>/', views.blog)
    
    return render (request, "entrada_ecoplaca.html", {'posts':posts, 'cate':c, 'base_url': current_url, 'urls': urls_relacionados,'titulo': "ECO ABDOMEN"})
 
    #--------------------------- categorias patologia pediatria-----------------------------
def blog_pediatria (request,post_id):
    posts= pediatria.objects.get(id=post_id)
    n= posts.categories.all()
    c=pediatria.objects.all()
    current_url= request.resolver_match.view_name 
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
    
    return render (request, "entrada_ecoplaca.html", {'posts':posts, 'cate':c, 'base_url': current_url, 'urls': urls_relacionados})

    #--------------------------- categorias patologia musculoesqueletico-----------------------------
def blog_musculo (request,post_id):
    posts= musculo.objects.get(id=post_id)
    n= posts.categories.all()
    c=musculo.objects.all()
    current_url= request.resolver_match.view_name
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
    
    return render (request, "entrada_ecoplaca.html", {'posts':posts, 'cate':c, 'base_url': current_url, 'urls': urls_relacionados})

#--------------------------- categorias patologia otros----------------------------

def entrada_otros (request,post_id):
    posts= otros.objects.get(id=post_id)
    n= posts.categories.all()
    c=otros.objects.all()
    current_url= request.resolver_match.view_name 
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
    return render (request, "entrada_ecoplaca.html", {'posts':posts, 'cate':c, 'base_url': current_url, 'urls': urls_relacionados})

#--------------------------- patologías/categorias globales-----------------------------

def patologia (request):
    
    return render(request, "blog/patologia.html" )
#---------------------------fisica y artefactos-----------------------------
def entrada_fisica (request,post_id):
    posts= fisica.objects.get(id=post_id)
    
    c=fisica.objects.all()
    current_url= request.resolver_match.view_name 

    return render (request, "entrada_ecoplaca.html", {'posts':posts, 'cate':c, 'base_url': current_url, 'titulo': "ECO FÍSICA"})

    #----------------------------------casos--------------------------------------------------#
def entrada_caso (request,post_id):
    posts= caso.objects.get(id=post_id)
    
    c=caso.objects.all()
    current_url= request.resolver_match.view_name 
    
    return render (request, "entrada_ecoplaca.html", {'posts':posts, 'cate':c, 'base_url': current_url, 'titulo': "ECO CASOS INTERESANTES"})
    
    #---------------------------otros----------------------------
