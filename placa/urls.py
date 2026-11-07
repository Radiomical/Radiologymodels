from django.urls import path
from . import views




urlpatterns = [

    path('placa/torax/<int:post_id>/', views.entrada_caso_placa, name="caso_placa"),
    path('placa/abdomen/<int:post_id>/', views.entrada_caso_placa_abdomen, name="caso_placa_abdomen"),
    path('placa/musculo/<int:post_id>/', views.entrada_caso_placa_musculo, name="caso_placa_musculo"),
    path('placa/tecnica/<int:post_id>/', views.entrada_tecnica, name="tecnica_placa"),
    path('placa/signos', views.signos_placa),
  
  
]