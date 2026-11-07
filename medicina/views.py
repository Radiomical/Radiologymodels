from django.shortcuts import render, get_object_or_404
from django.urls import path, resolve
from django.core.paginator import Paginator
import random
from .models import medicina, medicina_anatomia

# -------------------------------------------------- mas patologias medicas------------------------------------------------
def blog_medicina (request,post_id):
    posts= medicina.objects.get(id=post_id)
    n= medicina.objects.all()
    current_url= request.resolver_match.view_name    
    
    return render (request, "entrada_ecoplaca.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "LO MÁS MÉDICO"})
# -------------------------------------------------- anatomia------------------------------------------------
def blog_medicina_anatomia (request,post_id):
    posts= medicina_anatomia.objects.get(id=post_id)
    n= medicina.objects.all()    
    current_url= request.resolver_match.view_name
    
    return render (request, "entrada_ecoplaca.html", {'posts':posts, 'cate':n, 'base_url': current_url, 'titulo': "ANATOMÍA"})
