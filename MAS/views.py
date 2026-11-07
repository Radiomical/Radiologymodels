from django.shortcuts import render, get_object_or_404
from django.urls import path, resolve
from django.core.paginator import Paginator
import random
from .models import model_telemando, model_intervencion, model_sesiones
# Create your views here.
    #--------------------------- telemando-----------------------------

def telemando (request,post_id):
    posts= model_telemando.objects.get(id=post_id)
    n= model_telemando.objects.all()  
    current_url= request.resolver_match.view_name  
    
    return render (request, "entrada_tc.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "TELEMANDO"})
#---------------------------intervencion-----------------------------
def intervencion (request,post_id):
    posts= model_intervencion.objects.get(id=post_id)
    n= model_intervencion.objects.all()    
    current_url= request.resolver_match.view_name
    
    return render (request, "entrada_tc.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "INTERVENCIONISMO"})
#---------------------------sesiones-----------------------------
def sesiones (request,post_id):
    posts= model_sesiones.objects.get(id=post_id)
    n= model_sesiones.objects.all()    
    current_url= request.resolver_match.view_name
    
    return render (request, "entrada_tc.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "SESIONES"})
