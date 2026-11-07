from django.urls import path
from . import views

urlpatterns = [
    path('rm/patologia/abdomen/<int:post_id>/', views.blog_abdomenrm, name="rmabdomen"),
    path('rm/patologia/torax/<int:post_id>/', views.blog_rmtorax, name="rmtorax"),
    path('rm/patologia/neuro/<int:post_id>/', views.blog_rmneuro, name="rmneuro"),
    path('rm/patologia/otros/<int:post_id>/', views.blog_rmotros, name="rmotros"),
    path('rm/fisica/<int:post_id>/', views.entrada_fisicarm, name="fisicarm"),
    path('rm/casos/<int:post_id>/', views.entrada_casorm, name="casorm"),
    path('rm/novedades/<int:post_id>/', views.entrada_novedadesrm, name="novedadesrm"),
    path('rm/signos/<int:post_id>/', views.entrada_signosrm, name="signosrm"),
 
]