from django.shortcuts import render
from django.urls import path, resolve
from django.shortcuts import render, get_object_or_404
from placa.models import caso_placa, caso_placa_abdomen,caso_placa_musculo, tecnica, signo_placa
from django.core.paginator import Paginator
from django.contrib.contenttypes.models import ContentType
import random


# Create your views here.
    #----------------------------------casos torax--------------------------------------------------#
def entrada_caso_placa (request,post_id):
    posts= caso_placa.objects.get(id=post_id)
    c= caso_placa.objects.all()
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

    return render (request, "entrada_ecoplaca.html", {'posts':posts, 'cate':c, 'base_url': current_url, 'urls': urls_relacionados, 'titulo': "PLACA TÓRAX"})
    

#----------------------------------casos abdomen--------------------------------------------------#
def entrada_caso_placa_abdomen (request,post_id):
    posts= caso_placa_abdomen.objects.get(id=post_id)
    n= posts.categories.all()
    c= caso_placa_abdomen.objects.all()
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
     

    return render (request, "entrada_ecoplaca.html", {'posts':posts, 'cate':c, 'base_url': current_url, 'urls': urls_relacionados,'titulo': "PLACA ABDOMEN"})


#----------------------------------casos musculo--------------------------------------------------#
def entrada_caso_placa_musculo(request,post_id):
    posts= caso_placa_musculo.objects.get(id=post_id)
    n= posts.categories.all()
    c= caso_placa_musculo.objects.all()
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

    return render (request, "entrada_ecoplaca.html", {'posts':posts, 'cate':c, 'base_url': current_url, 'urls': urls_relacionados,'titulo': "PLACA MÚSCULO"})

    #----------------------------------tecnica y otros--------------------------------------------------#
def entrada_tecnica(request,post_id):
    posts= tecnica.objects.get(id=post_id)
    n=  tecnica.objects.all()
    current_url= request.resolver_match.view_name 

    return render (request, "entrada_ecoplaca.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "PLACA TÉCNICA"})

#----------------------------------tecnica y otros--------------------------------------------------#
def signos_placa (request):
    categorias= signo_placa.objects.all()


    return render (request, "signosplaca.html", {'categorias': categorias,'titulo': "PLACA SIGNOS"})
