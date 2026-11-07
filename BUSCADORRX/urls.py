from django.urls import path
from . import views

urlpatterns = [
 
    path('buscadorrx/', views.buscadorrx),
    path('resultadosbuscadorrx/', views.resultadosbuscadorrx),
 
   

]
