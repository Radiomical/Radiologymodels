from Webb.edicion import EntradaAdmin
from django.contrib import admin
from .models import model_telemando, model_intervencion, model_sesiones
# Register your models here.
#----------------------------------Categorias telemando-------------------------------------------------# 
class model_telemandoAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .
    #para cambiar el nombre de post categories y que te aparezca en el panel de administrador es la ultima linea de la def .
        #----------------------------------Categorias intervencion--------------------------------------------------#
class model_intervencionAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'utilidades')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .

#----------------------------------Categorias sesiones-------------------------------------------------
class model_sesionesAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'utilidades')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .
    #para cambiar el nombre de post categories y que te aparezca en el panel de administrador es la ultima linea de la def .


        #----------------------------------patologia telemando--------------------------------------------------#
admin.site.register(model_telemando,model_telemandoAdmin)
#----------------------------------patologia intervencion--------------------------------------------------#
admin.site.register(model_intervencion,model_intervencionAdmin)
#----------------------------------sesion--------------------------------------------------#
admin.site.register(model_sesiones,model_sesionesAdmin)
