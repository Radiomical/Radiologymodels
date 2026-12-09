from Webb.edicion import EntradaAdmin
from django.contrib import admin
from AVANCE.models import entrada_IA, Herramienta_IA, Noticia_IA, Proyecto_IA, entrada_Neuro, Noticia_Neuro, Escrito_Pensamiento, Frase_Pensamiento


# Register your models here.
# sdipr= superuser
#----------------------------------Categorias ia--------------------------------------------------# 
class entrada_IAAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

class Herramienta_IAAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

class Noticia_IAAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

class Proyecto_IAAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

#----------------------------------Categorias Neuro--------------------------------------------------# 

class entrada_NeuroAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

class Noticia_NeuroAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')    
 #----------------------------------Categorias Pensamiento-------------------------------------------------# 

class Escrito_PensamientoAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

class Frase_PensamientoAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')    

#---------------- IA----------------------------    
admin.site.register(entrada_IA,entrada_IAAdmin)
admin.site.register(Herramienta_IA,Herramienta_IAAdmin)
admin.site.register(Noticia_IA,Noticia_IAAdmin)
admin.site.register(Proyecto_IA,Proyecto_IAAdmin)

#---------------- Neuro----------------------------    
admin.site.register(entrada_Neuro,entrada_NeuroAdmin)
admin.site.register(Noticia_Neuro,Noticia_NeuroAdmin)


#---------------- Pensamiento----------------------------    
admin.site.register(Escrito_Pensamiento,Escrito_PensamientoAdmin)
admin.site.register(Frase_Pensamiento,Frase_PensamientoAdmin)