from Webb.edicion import EntradaAdmin
from django.contrib import admin
from cuestionario.models import Cliente
from cuestionario.models import TiposPersonalidades, Resultadosbusquedas, Categoriaresultadosbusqueda, Informepredefinido

# Register your models here.
# sdipr= superuser
admin.site.register(Cliente)
admin.site.register(TiposPersonalidades)


#----------------------------------Categorias abdomen--------------------------------------------------# 
class ResultadosbusquedasAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')
    
class CategoriaresultadosbusquedaAdmin(admin.ModelAdmin):
 
    search_fields=('title',  )

class InformepredefinidoAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
 
     
 
    # El obj hara referencia a que en cada fila/elento/instancia se estará recorriendo lo que ponemos debajo de la clase .
    #recorre en forma de lista(gracias a la coma y el join) esto permite accedel al campo manytomany .
    #para cambiar el nombre de post categories y que te aparezca en el panel de administrador es la ultima linea de la def .
 
#----------------------------------patologia abdomen--------------------------------------------------#
admin.site.register(Resultadosbusquedas,ResultadosbusquedasAdmin)
admin.site.register(Categoriaresultadosbusqueda,CategoriaresultadosbusquedaAdmin)
admin.site.register(Informepredefinido,InformepredefinidoAdmin)
 