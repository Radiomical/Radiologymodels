from django.urls import path
from . import views

urlpatterns = [
    path('tc/patologia/abdomen/<int:post_id>/', views.blog_abdomentc, name="tcabdomen"),
    path('tc/patologia/torax/<int:post_id>/', views.blog_tctorax, name="tctorax"),
    path('tc/patologia/neuro/<int:post_id>/', views.blog_tcneuro, name="tcneuro"),
    path('tc/patologia/otros/<int:post_id>/', views.blog_tcotros, name="tcotros"),
    path('tc/fisica/<int:post_id>/', views.entrada_fisicatc, name="fisicatc"),
    path('tc/casos/<int:post_id>/', views.entrada_casotc, name="casotc"),
    path('tc/novedades/<int:post_id>/', views.entrada_novedadestc, name="novedadestc"),
    path('tc/signos/<int:post_id>/', views.entrada_signostc, name="signostc"),
     
]



