from django.urls import path
from . import views
 
app_name = 'algoritmos'


urlpatterns = [
     path('algoritmosdiagnosticos/', views.mostraralgoritmos, name='mostraralgoritmos'),
     path('algoritmosdiagnosticos/TIRADS/', views.TIRADS, name='TIRADS'),
     path('algoritmosdiagnosticos/INCIDENTALOMA/', views.INCIDENTALOMA, name='INCIDENTALOMA'),
     path('algoritmosdiagnosticos/ORADS/', views.ORADS, name='ORADS'),
          

]
 
 