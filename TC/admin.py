from django.contrib import admin
from .models import tcabdomen,  tctorax, tcneuro,  tcotros,  fisicatc,  casotc,  novedadestc,  signostc 

# Register your models here.
#----------------------------------Categorias abdomen--------------------------------------------------# 
class tcabdomenAdmin(admin.ModelAdmin):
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
class tcneurorAdmin(admin.ModelAdmin):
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
class tcotrosAdmin(admin.ModelAdmin):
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
class tctoraxAdmin(admin.ModelAdmin):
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

class fisicatcAdmin(admin.ModelAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'contenido')
    date_hierarchy= ('published')
    list_filter= ('title','published')

 
#----------------------------------casos--------------------------------------------------#
class casotcAdmin(admin.ModelAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

 
#----------------------------------novedadeds--------------------------------------------------#
class novedadestcAdmin(admin.ModelAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

 

#----------------------------------signos--------------------------------------------------#
class signostcAdmin(admin.ModelAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

 


#----------------------------------patologia abdomen--------------------------------------------------#
admin.site.register(tcabdomen,tcabdomenAdmin)
 
#----------------------------------patologia ptorax--------------------------------------------------#
admin.site.register(tctorax,tctoraxAdmin)
 
#----------------------------------patologia neuro-------------------------------------------------#
admin.site.register(tcneuro,tcneurorAdmin)
 
#----------------------------------patologia otros-------------------------------------------------#
admin.site.register(tcotros, tcotrosAdmin)
 
#----------------------------------fisica--------------------------------------------------#
admin.site.register(fisicatc,fisicatcAdmin)
 
#----------------------------------casos--------------------------------------------------#
admin.site.register(casotc,casotcAdmin)
 
#----------------------------------novedadeds--------------------------------------------------#
admin.site.register(signostc,signostcAdmin)
 
#----------------------------------signos--------------------------------------------------#