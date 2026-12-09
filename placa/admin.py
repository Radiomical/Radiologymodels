from Webb.edicion import EntradaAdmin
from django.contrib import admin
from .models import caso_placa, caso_placa_abdomen, caso_placa_musculo, tecnica, signo_placa

# Register your models here.
# -------------------------------caso placa torax----------------------

class caso_placaAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')


#----------------------------------casos placa abdomen--------------------------------------------------#
class caso_placa_abdomenAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

#----------------------------------casos placa musculo--------------------------------------------------#

class caso_placa_musculoAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')

        #----------------------------------tecnica y otros--------------------------------------------------#
class tecnicaAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('title','published')
#----------------------------------signos--------------------------------------------------#
class signo_placaAdmin(EntradaAdmin):
    readonly_fields= ('created','updated')
    list_display=('title','published')
    ordering= ( 'published','created')
    search_fields=('title', 'content')
    date_hierarchy= ('published')
    list_filter= ('published', 'created')





#----------------------------------casos placa torax--------------------------------------------------#
admin.site.register(caso_placa,caso_placaAdmin)
#----------------------------------casos placa abdomen--------------------------------------------------#
admin.site.register(caso_placa_abdomen,caso_placa_abdomenAdmin)
#----------------------------------casos placa musculo--------------------------------------------------#
admin.site.register(caso_placa_musculo,caso_placa_musculoAdmin)
#----------------------------------casos tecnica y otros--------------------------------------------------#
admin.site.register(tecnica,tecnicaAdmin)
#----------------------------------signos--------------------------------------------------#
admin.site.register(signo_placa,signo_placaAdmin)
