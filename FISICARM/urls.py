"""Rutas relativas al prefijo que define Webb/urls.py."""

from django.urls import path

from . import views

# El espacio de nombres permite usar «fisicarm:inicio» sin colisionar con otras portadas.
app_name = "fisicarm"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("capitulos/<slug:slug>/", views.capitulo, name="capitulo"),
    path("figuras/<uuid:uid>/", views.figura, name="figura"),
]
