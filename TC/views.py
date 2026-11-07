from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.urls import path, resolve
import random
from .models import tcabdomen, tctorax,  tcneuro,  tcotros, fisicatc,  novedadestc, casotc, signostc 
# Create your views here.
    #--------------------------- categorias patologia abdomen-----------------------------
def blog_abdomentc (request,post_id):
    posts= tcabdomen.objects.get(id=post_id)
    n= tcabdomen.objects.all()    
    current_url= request.resolver_match.view_name 
    
    return render (request, "entrada_tc.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "TC ABDOMEN" })
    

 
    #--------------------------- categorias patologia doppler-----------------------------
def blog_tctorax (request,post_id):
    posts= tctorax.objects.get(id=post_id)
    n= tctorax.objects.all()
    current_url= request.resolver_match.view_name
    
    return render (request, "entrada_tc.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "TC TÓRAX" })
    

 
    #--------------------------- categorias patologia neuro----------------------------
def blog_tcneuro (request,post_id):
    posts= tcneuro.objects.get(id=post_id)
    n= tcneuro.objects.all()
    current_url= request.resolver_match.view_name 
    
    return render (request, "entrada_tc.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "TC NEURO" })
    

 
    #--------------------------- categorias patologia otros-----------------------------
def blog_tcotros(request,post_id):
    posts= tcotros.objects.get(id=post_id)
    n= tcotros.objects.all()
    current_url= request.resolver_match.view_name 

    return render (request, "entrada_tc.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "TC OTRA PATOLOGÍA" })
    
 
#--------------------------- patologías/categorias globales-----------------------------


    #---------------------------fisica y maquinaria-----------------------------
def entrada_fisicatc (request,post_id):
    posts= fisicatc.objects.get(id=post_id)
    n= fisicatc.objects.all()
    current_url= request.resolver_match.view_name 

    return render (request, "entrada_tc.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "TC FÍSICA" })
    

 

    #----------------------------------casos--------------------------------------------------#
def entrada_casotc (request,post_id):
    posts= casotc.objects.get(id=post_id)
    n= casotc.objects.all()
    current_url= request.resolver_match.view_name 

    return render (request, "entrada_tc.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "TC CASOS INTERESANTES" })
    

 
    #---------------------------novedades-----------------------------
def entrada_novedadestc (request,post_id):
    posts= novedadestc.objects.get(id=post_id)
    n= novedadestc.objects.all()
    current_url= request.resolver_match.view_name

    return render (request, "entrada_tc.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "TC NOVEDADES" })
    

 
#----------------------------------signos--------------------------------------------------#

def entrada_signostc (request,post_id):
    posts= signostc.objects.get(id=post_id)
    n= signostc.objects.all()
    current_url= request.resolver_match.view_name

    return render (request, "entrada_tc.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "TC SIGNOS" })
    

 