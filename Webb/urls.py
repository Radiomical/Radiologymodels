"""Webb URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
"""PAra tener una referencia de si tenemos activado o no el debug es lo siguiente"""
from django.conf import settings
from django_otp.admin import OTPAdminSite

admin.site.__class__ = OTPAdminSite

urlpatterns = [

    path('mysecretadminpanel/', admin.site.urls),
    path('django_plotly_dash/', include('django_plotly_dash.urls')),
    # La biblioteca nueva tiene su propio prefijo. RM conserva /rm/fisica/<id>/.
    path('fisica-rm/', include('FISICARM.urls')),
    path('', include('cuestionario.urls')),
    path('', include(('blog.urls', 'blog'), namespace='blog')),
    path('', include(('placa.urls', 'placa'), namespace='placa')),
    path('', include(('TC.urls', 'TC'), namespace='TC')),
    path('', include(('RM.urls', 'RM'), namespace='RM')),
    path('', include(('medicina.urls', 'medicina'), namespace='medicina')),
    path('', include(('MAS.urls', 'MAS'), namespace='MAS')),
    path('', include('algoritmos.urls')),
    path('', include('BUSCADORRX.urls')),
    path('', include('AVANCE.urls')),

]
"""Si tenemos el debug en marcha activamos la opcion de servir ficheros media en la MEDIA_URL que los buscara en MEDIA_ROOT"""
if settings.DEBUG:
    from django.conf.urls.static import static
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
