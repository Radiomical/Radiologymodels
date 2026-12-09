from Webb.edicion import EntradaAdmin
from django.contrib import admin
from .models import medicina, medicina_anatomia
# Register your models here.s
#----------------------------------Categorias medicina-------------------------------------------------# 
class medicinaAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .
    #para cambiar el nombre de post categories y que te aparezca en el panel de administrador es la ultima linea de la def .
#----------------------------------Categorias medicina anatomia-------------------------------------------------# 
class medicina_anatomiaAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .
    #para cambiar el nombre de post categories y que te aparezca en el panel de administrador es la ultima linea de la def .

#----------------------------------patologia medicina--------------------------------------------------#
admin.site.register(medicina,medicinaAdmin)
#----------------------------------patologia anatomia--------------------------------------------------#
admin.site.register(medicina_anatomia,medicina_anatomiaAdmin)
