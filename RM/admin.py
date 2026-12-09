from Webb.edicion import EntradaAdmin
from django.contrib import admin
from .models import rmabdomen, rmtorax,  rmneuro,  rmotros,  fisicarm,  casorm,  novedadesrm,  signosrm

# Register your models here.
#----------------------------------Categorias abdomen--------------------------------------------------# 
class rmabdomenAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .
    #para cambiar el nombre de post categories y que te aparezca en el panel de administrador es la ultima linea de la def .

 
        #----------------------------------Categorias patologia neuro--------------------------------------------------#
class rmneurorAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'utilidades')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .
    #para cambiar el nombre de post categories y que te aparezca en el panel de administrador es la ultima linea de la def .
 
 #----------------------------------Categorias patologia otros--------------------------------------------------#     
class rmotrosAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'contenido')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .
    #para cambiar el nombre de post categories y que te aparezca en el panel de administrador es la ultima linea de la def .

 
#----------------------------------Categorias patologia torax--------------------------------------------------# 
class rmtoraxAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'contenido')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .
    #para cambiar el nombre de post categories y que te aparezca en el panel de administrador es la ultima linea de la def .

 
#----------------------------------fisica--------------------------------------------------#

class fisicarmAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'contenido')
    date_hierarchy= ('published')
    list_filter= ('title','published')

 
#----------------------------------casos--------------------------------------------------#
class casormAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

 
#----------------------------------novedadeds--------------------------------------------------#
class novedadesrmAdmin(admin.ModelAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')


 


#----------------------------------signos--------------------------------------------------#
class signosrmAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

 


#----------------------------------patologia abdomen--------------------------------------------------#
admin.site.register(rmabdomen,rmabdomenAdmin)
 
#----------------------------------patologia ptorax--------------------------------------------------#
admin.site.register(rmtorax,rmtoraxAdmin)
 
#----------------------------------patologia neuro-------------------------------------------------#
admin.site.register(rmneuro,rmneurorAdmin)
 
#----------------------------------patologia otros-------------------------------------------------#
admin.site.register(rmotros, rmotrosAdmin)
 
#----------------------------------fisica--------------------------------------------------#
admin.site.register(fisicarm,fisicarmAdmin)
 
#----------------------------------casos--------------------------------------------------#
admin.site.register(casorm,casormAdmin)
 
#----------------------------------novedadeds--------------------------------------------------#
admin.site.register(signosrm,signosrmAdmin)
 
#----------------------------------signos--------------------------------------------------#