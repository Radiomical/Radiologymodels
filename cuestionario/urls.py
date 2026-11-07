from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio),
    path('indice/', views.indice),   
    path('contacto/', views.contacto),
    path('inicio/', views.inicio, name="inicio"),
    path('muypronto/', views.muypronto, name="muypronto"),
    path('cookies/', views.cookies),
    path('buscador/', views.buscador),
    path('resultadosbusqueda/', views.resultadosbusqueda),
    path('resultadosbusqueda/<int:post_id>/', views.resultado),
    path('post-radiologymodels/', views.get_portal_posts, name='get_portal_posts'),
    path('listainformepredefinido/', views.listainformepredefinido, name='listainformepredefinido'),
    path('informepredefinido/<int:post_id>/', views.informepredefinido, name='informepredefinido'),
    

]


