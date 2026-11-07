from django.urls import path
from . import views

urlpatterns = [
    path('ecografia/patologia/abdomen/<int:post_id>/', views.blog, name="blog"),
    path('ecografia/patologia/pediatria/<int:post_id>/', views.blog_pediatria, name="pediatria"),
    path('ecografia/patologia/musculo/<int:post_id>/', views.blog_musculo, name="musculo"),
    path('ecografia/fisica/<int:post_id>/', views.entrada_fisica, name="fisica"),
    path('ecografia/caso/<int:post_id>/', views.entrada_caso, name="caso"),
    path('ecografia/otros/<int:post_id>/', views.entrada_otros, name="otros"),
]