from django.urls import path
from . import views

urlpatterns = [
 
    path('categorias_avance/', views.categoria_avance),   
    path('IA_base/', views.IA_base),   
    path('IA_base/entrada_IA/<int:post_id>/', views.IA_entrada,  name='IA_entrada' ),   
    path('IA_base/Proyecto_IA/<int:post_id>/', views.IA_proyecto, name='IA_proyecto'),
    path('IA_base/Noticias/<int:post_id>/', views.IA_noticia, name='IA_noticia'),
    path('IA_base/herramientas/<int:post_id>/', views.IA_herramienta, name='IA_herramienta'),

    path('Neuro_base/', views.Neuro_base),   
    path('Neuro_base/entrada_Neuro/<int:post_id>/', views.Neuro_entrada,  name='Neuro_entrada' ),  
    path('Neuro_base/noticias_Neuro/<int:post_id>/', views.Neuro_noticia, name='Neuro_noticia'), 

    path('Pensamiento_base/', views.Pensamiento_base),   
    path('Pensamiento_base/escritos/<int:post_id>/', views.Escritos_Pensamiento,  name='escritos' ),  
    path('Pensamiento_base/frases/<int:post_id>/', views.Frases_Pensamiento, name='frases'), 
     
]


 