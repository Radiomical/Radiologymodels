from django.shortcuts import render
from .models import *
from django.shortcuts import render, redirect, get_object_or_404
 
 


def mostraralgoritmos (request):
      
   return render (request, "mostraralgoritmos.html")

def TIRADS(request):
    # Obtenemos el perfil del usuario actual
 
    return render(request, 'TIRADS.html')
       

def INCIDENTALOMA(request):
     
     pass
def ORADS(request):

    return render(request, 'ORADS.html')
 
# Create your views here.
