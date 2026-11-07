from django.urls import path
from . import views

urlpatterns = [
    path('mas/telemando/<int:post_id>/', views.telemando, name="telemando"),
    path('mas/intervencion/<int:post_id>/', views.intervencion, name="intervencion"),
    path('mas/sesion/<int:post_id>/', views.sesiones, name="sesion"),
]