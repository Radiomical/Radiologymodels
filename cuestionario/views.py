import requests
from django.shortcuts import render
from django.http import HttpResponse
from blog.models import *
from placa.models import *
from TC.models import *
from django.core.mail import send_mail, BadHeaderError
from django.conf import settings
from cuestionario.form import FormularioContacto
from RM.models import *
from MAS.models import *
from medicina.models import  *
from cuestionario.models import Categoriaresultadosbusqueda, Informepredefinido, Resultadosbusquedas
from django.core.paginator import Paginator
from django.contrib.contenttypes.models import ContentType
import os





# Create your views here.
# <form action="/busqueda" method= "GET"> action =busqueda es la vista
#{%csrf_token%} es un metodo de seguridad para cuando te envian cosas;por ejemplo en un formulario de contacto

# def contacto (request):

    # if  request.method== "POST":

          #asunto= request.POST["menj"]
          #mensaje= request.POST["eml"] +"   "+  request.POST["menjjj"]
          #email_from= settings.EMAIL_HOST_USER
          #correodellegada= ["sdiprados@gmail.com"]
          #send_mail(asunto, mensaje,email_from,correodellegada)


          #return render (request, "gracias.html" )
     #return render (request, "contacto.html" )




def contacto (request):
     if  request.method== "POST":
          miFormulario= FormularioContacto(request.POST)
          if miFormulario.is_valid():
               data_content = miFormulario.cleaned_data
               print(data_content)
               try:
                    send_mail(data_content['asunto'], data_content['mensaje'], data_content['email'], ['paginaradiologica@gmail.com'])
                    return render (request, "gracias.html" )
               except BadHeaderError:
                    return HttpResponse('Invalid header found.')
     else:
          miFormulario= FormularioContacto()
     return  render(request, "formulario_contacto.html", {"form":miFormulario})

def inicio (request):


     return render (request, "index.html")

 

def cookies (request):

     return render(request, "aviso-cookies.html")


def muypronto(request):

     return render(request, "muypronto.html")

def indice(request):
#-------------------------------------- eco---------------------------------------------------
        entradaabdomen= Post.objects.all
        entradapediatria=pediatria.objects.all
        entradamusculo=musculo.objects.all
        entradaotros=otros.objects.all
        entradafisica=fisica.objects.all
        entradacaso=caso.objects.all
        #-------------------------------------- placa---------------------------------------------------
        placatorax= caso_placa.objects.all
        placaabdomen= caso_placa_abdomen.objects.all
        placamusculo= caso_placa_musculo.objects.all
        placasigno= signo_placa.objects.all
#-------------------------------------- TC---------------------------------------------------
        tcsabdomen= tcabdomen.objects.all
        tcstorax=tctorax.objects.all
        tcsneuro=tcneuro.objects.all

        tcsotros=tcotros.objects.all
        tcnovedades=novedadestc.objects.all
        tcsfisica=fisicatc.objects.all
        tcscaso=casotc.objects.all
        tcssignos=signostc.objects.all
#-------------------------------------- RM---------------------------------------------------
        rmsabdomen= rmabdomen.objects.all
        rmstorax=rmtorax.objects.all
        rmsneuro=rmneuro.objects.all
        rmsotros=rmotros.objects.all
        rmsnovedades=novedadesrm.objects.all
        rmsfisica=fisicarm.objects.all
        rmscaso=casorm.objects.all
        rmssignos=signosrm.objects.all
#-------------------------------------- OTROS---------------------------------------------------
        medicinas= medicina.objects.all
        medicinas_anatomia= medicina_anatomia.objects.all
        models_intervencion=model_intervencion.objects.all
        models_sesiones=model_sesiones.objects.all
        models_telemando=model_telemando.objects.all



        return render (request, "indice.html", {"entradasabdomen": entradaabdomen, "entradaspediatria": entradapediatria, "entradasfisica": entradafisica, "entradasmusculo": entradamusculo, "entradasotros": entradaotros, "entradascaso": entradacaso,  "placassigno": placasigno,  "placastorax": placatorax,  "placasmusculo": placamusculo,  "placasabdomen": placaabdomen,  "tcssignoss": tcssignos,  "tcscasos": tcscaso,  "tcsfisicas": tcsfisica,  "tcsnovedadess": tcnovedades,  "tcsotross": tcsotros,  "tcsneuros": tcsneuro, "tcstoraxs": tcstorax,  "tcsabdomens": tcsabdomen, "rmsignoss": rmssignos,  "rmcasos": rmscaso,  "rmsfisicas": rmsfisica,  "rmnovedadess": rmsnovedades,  "rmotross": rmsotros,  "rmneuros": rmsneuro,  "rmtoraxs": rmstorax,  "rmabdomens": rmsabdomen, "medicina":medicinas, "medicina_anatomia":medicinas_anatomia, "model_intervencion":models_intervencion, "sesion": models_sesiones, "telemando": models_telemando})

#-------------------------------------- BUSQUEDA CASOS---------------------------------------------------



def buscador(request):
    categorias_count = Categoriaresultadosbusqueda.objects.count()
    mostrar_termino = Resultadosbusquedas.objects.all().order_by('title')
   


    return render(request, "buscador.html",{'categorias_count': categorias_count, 'mostrar_terminos': mostrar_termino})
    
def resultadosbusqueda(request):

    if 'cuestt' in request.GET  :
        a = request.GET['cuestt']
        categorias = Categoriaresultadosbusqueda.objects.filter(title__icontains=a)


        if categorias :
            paginator= Paginator (categorias,10)
            page=request.GET.get('page')
            categorias= paginator.get_page(page)
            return render(request, "resultadosbusqueda.html", {"categorias": categorias, "query": a})


    return render(request, "buscador.html")



def resultado (request,post_id):
    posts= Resultadosbusquedas.objects.get(id=post_id)

    #ruta= path('ecografia/patologia/abdomen/<int:post_id>/', views.blog)

    return render (request, "resultados_casos.html", {'posts':posts, 'titulo': "RESULTADOS BÚSQUEDAS"})


def get_portal_posts(request):
     url = 'https://portal.radiologymodels.com/api/get/posts'
     token = os.getenv('RADIOLOGYMODELS_PORTAL_TOKEN')
     if not token:
          return render(request, 'portal-radiologymodels.html', {'portal_no_disponible': True})
     headers = {'Authorization': 'Token ' + token}

     try:
          response = requests.get(url, headers=headers, timeout=15)
     except requests.RequestException:
          return render(request, 'portal-radiologymodels.html', {'portal_no_disponible': True})
     abdomen_posts = list()
     torax_posts = list()
     ginecologia_posts = list()
     pediatria_posts = list()
     neuro_posts = list()
     musculo_posts = list()
     otros_posts = list()

     if response.status_code == 200:
          data = response.json()
          if data:
               for post in data:
                    if post['categoria'].lower() == 'abdomen':
                         abdomen_posts.append(post)
                    elif post['categoria'].lower() == 'torax':
                         torax_posts.append(post)
                    elif post['categoria'].lower() == 'ginecología':
                         ginecologia_posts.append(post)
                    elif post['categoria'].lower() == 'pediatría':
                         pediatria_posts.append(post)
                    elif post['categoria'].lower() == 'neurología':
                         neuro_posts.append(post)
                    elif post['categoria'].lower() == 'musculoesquelético':
                         musculo_posts.append(post)
                    elif post['categoria'].lower() == 'otras':
                         otros_posts.append(post)

     return render(request, 'portal-radiologymodels.html', {'abdomen_posts': abdomen_posts, 'torax_posts': torax_posts, 'ginecologia_posts': ginecologia_posts, 'pediatria_posts': pediatria_posts, 'neuro_posts': neuro_posts, 'musculo_posts': musculo_posts, 'otros_posts': otros_posts})


def listainformepredefinido(request):
    lista = Informepredefinido.objects.all()
    listaeco = lista.filter(modalidad_imagen__icontains='ecografia')
    listaTC = lista.filter(modalidad_imagen__icontains='tomografia')

    return render(request, "listainformepredefinido.html", {"Informepredefinidos_ECO": listaeco, "Informepredefinidos_TC": listaTC})


def informepredefinido (request,post_id ):
     posts= Informepredefinido.objects.get(id=post_id)
    
     return render(request, "informepredefinido.html", {'posts':posts, 'titulo': "Informes Tipo"})

     '''
def busqueda(request):
   # mensaje= "El cuestionario buscado es: %r" %request.GET ["cuest"]
   if  request.GET ["cuest"]:

        a= request.GET ["cuest"]
#-------------------------------------- eco---------------------------------------------------
        entradaabdomen= Post.objects.filter(title__icontains = a)
        entradapediatria=pediatria.objects.filter(title__icontains=a)
        entradamusculo=musculo.objects.filter(title__icontains=a)
        entradaotros=otros.objects.filter(title__icontains=a)
        entradafisica=fisica.objects.filter(title__icontains=a)
        entradacaso=caso.objects.filter(title__icontains=a)
        #-------------------------------------- placa---------------------------------------------------
        placatorax= caso_placa.objects.filter(title__icontains = a)
        placaabdomen= caso_placa_abdomen.objects.filter(title__icontains = a)
        placamusculo= caso_placa_musculo.objects.filter(title__icontains = a)
        placasigno= signo_placa.objects.filter(title__icontains = a)
#-------------------------------------- TC---------------------------------------------------
        tcsabdomen= tcabdomen.objects.filter(title__icontains = a)
        tcstorax=tctorax.objects.filter(title__icontains=a)
        tcsneuro=tcneuro.objects.filter(title__icontains=a)
        tcsotros=tcotros.objects.filter(title__icontains=a)
        tcnovedades=novedadestc.objects.filter(title__icontains=a)
        tcsfisica=fisicatc.objects.filter(title__icontains=a)
        tcscaso=casotc.objects.filter(title__icontains=a)
        tcssignos=signostc.objects.filter(title__icontains=a)
        #-------------------------------------- RM---------------------------------------------------
        rmsabdomen= rmabdomen.objects.filter(title__icontains = a)
        rmstorax=rmtorax.objects.filter(title__icontains=a)
        rmsneuro=rmneuro.objects.filter(title__icontains=a)
        rmsotros=rmotros.objects.filter(title__icontains=a)
        rmnovedades=novedadesrm.objects.filter(title__icontains=a)
        rmsfisica=fisicarm.objects.filter(title__icontains=a)
        rmscaso=casorm.objects.filter(title__icontains=a)
        rmssignos=signosrm.objects.filter(title__icontains=a)
        #-------------------------------------- OTROS---------------------------------------------------
        medicinas= medicina.objects.filter(title__icontains=a)
        medicinasanatomia= medicina_anatomia.objects.filter (title__icontains=a)
        modelsintervencion=model_intervencion.objects.filter(title__icontains=a)
        modelssesiones=model_sesiones.objects.filter(title__icontains=a)
        modelstelemando=model_telemando.objects.filter(title__icontains=a)





        return render (request, "resultados_entradas.html", {"entradasabdomen": entradaabdomen, "entradaspediatria": entradapediatria, "entradasfisica": entradafisica, "entradasmusculo": entradamusculo, "entradasotros": entradaotros, "entradascaso": entradacaso,  "placassigno": placasigno,  "placastorax": placatorax,  "placasmusculo": placamusculo,  "placasabdomen": placaabdomen,  "tcssignoss": tcssignos,  "tcscasos": tcscaso,  "tcsfisicas": tcsfisica,  "tcsnovedadess": tcnovedades,  "tcsotross": tcsotros,  "tcsneuros": tcsneuro,  "tcstoraxs": tcstorax,  "tcsabdomens": tcsabdomen,"rmssignoss": rmssignos,  "rmscasos": rmscaso,  "rmsfisicas": rmsfisica,  "rmsnovedadess": rmnovedades,  "rmsotross": rmsotros,  "rmsneuros": rmsneuro,  "rmstoraxs": rmstorax,  "rmsabdomens": rmsabdomen, "medicina":medicinas, "medicina_anatomia":medicinasanatomia, "model_intervencion":modelsintervencion, "sesion": modelssesiones, "telemando": modelstelemando, "query":a} )
   else :

        return render (request,"vuelveabuscar.html")


'''
