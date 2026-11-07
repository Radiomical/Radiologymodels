from django.urls import path
from . import views


urlpatterns = [
    path('medicina/medicina/<int:post_id>/', views.blog_medicina, name="medicina"),
    path('medicina/anatomia/<int:post_id>/', views.blog_medicina_anatomia, name="anatomia"),
 
 
]

