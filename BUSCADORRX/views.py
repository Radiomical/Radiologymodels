from django.shortcuts import render
import requests
from bs4 import BeautifulSoup
from django.http import HttpResponse
from django.http import HttpResponseRedirect
# Create your views here.
# Instalanción de pip install Django requests beautifulsoup4
# Parametros basicos: host del sitio, useragent (nuestro pc y navegador web), accept: como queremos recivbir la informacion:html, accept-lengauges: español
# codigos de respuesta: 1 informativa, 2 correcta, 3 redireccion, 4 error del cliente, 5 error servidor.

# instalamos e importamos selenium
 
# instalamos pip install googletrans==4.0.0-rc1
from googletrans import Translator
def buscadorrx(request):

    return render(request, "buscadorrx.html" )
 
from googletrans import Translator

def resultadosbuscadorrx(request):
    if 'cuestt' in request.GET:
        a = request.GET['cuestt']
        if not a:
            # Redirige al usuario a la página de inicio
            return HttpResponseRedirect('/')
 
        # NAVEGAR A-------------------------- RADIOLOGYASSISTANT------------------------------------
        # Traducimos al ingles
        translator = Translator()
        traduccion = translator.translate(a, src='es', dest='en')
        texto_traduccion=traduccion.text
        texto = texto_traduccion.replace(" ", "+")
 
        resultados_assistant = []
        resultados = []
        radiopedia_data = []

        
        url = f"https://radiologyassistant.nl/search?q={texto}"

        
        response = requests.get(url)
        
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        lists = soup.find_all("ul", class_="list-none")
        
       

        # Inicializa listas para almacenar enlaces y títulos
 
        resultados_assistant = []

        # Itera sobre las listas
        for lista in lists:
            # Encuentra todos los elementos <li> dentro de la lista
            items = lista.find_all("li")
            
            for item in items:
                # Encuentra el elemento "a" que contiene el enlace y el título
                link_element = item.find("a")
                
                # Extrae el enlace (atributo "href") y el título (atributo "title")
                try:
                    enlace = "https://radiologyassistant.nl" + link_element["href"]  
                    titulo = link_element["title"]
                    resultados_assistant.append({"title_assistant": titulo, "link_assistant": enlace})
                except:
                    pass
                
# NAVEGAR A-------------------------- SERAM------------------------------------

        # Supongamos que la URL está formateada correctamente
        url = f"https://piper.espacio-seram.com/index.php/seram/search/search?query={a}"

        # Realiza una solicitud HTTP para obtener el contenido de la página
        response = requests.get(url)

        # Verifica si la solicitud fue exitosa
        if response.status_code == 200:
            # Crea un objeto BeautifulSoup a partir del contenido HTML
            soup = BeautifulSoup(response.text, 'html.parser')
             
            # Inicializa una lista para almacenar los resultados
            resultados = []

            # Encuentra todos los elementos con la clase "obj_article_summary"
            result_articles = soup.find_all('div', class_='obj_article_summary')
        # Itera a través de los elementos encontrados y extrae los enlaces y títulos
        for article in result_articles:
            title_element = article.find('h2', class_='title')
            fecha_element = article.find('div', class_='published').text
            autor_element=article.find('div', class_='authors').text
            if title_element:
                title = title_element.text.strip()  # Extrae el texto del título
                link_element = title_element.find('a')
                if link_element:
                    try:
                        link = link_element['href']  # Obtiene el valor del atributo href del enlace
                        resultados.append({"titulo": title, "enlace": link, "fecha_element": fecha_element, "autor_element":autor_element })
                    except:
                        pass
        else:
            print(f"La solicitud a la URL {url} no fue exitosa.")

 
# NAVEGAR A-------------------------- radiopedia------------------------------------
        url = f"https://radiopaedia.org/search?scope=articles&commit=Search&q={texto}"

        # Realiza una solicitud HTTP para obtener el contenido de la página
        response = requests.get(url)
        

        if response.status_code == 200:
            # Crea un objeto BeautifulSoup a partir del contenido HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            # Encuentra todos los elementos con la clase "search-result"
            elements = soup.find_all("a", class_="search-result search-result-article")
            radiopedia_data = []
 
            for result in elements:
                # Encuentra los elementos con las clases "search-result-title-text" y "search-result-body"
                titulo = result.find("h4", class_="search-result-title-text").text
                texto_radiopedia = result.find("div", class_="search-result-body").text
                # Encuentra el enlace dentro del elemento "a"
                link_radiopedia = "https://radiopaedia.org" + result['href']
                                 
                radiopedia_data.append({"titulo": titulo, "enlace_radiopedia": link_radiopedia,"texto_radiopedia":texto_radiopedia})
                 
        else:
            print(f"La solicitud a la URL {url} no fue exitosa.")

       
        return render(request, "resultadosbuscadorrx.html",{'resultados': resultados, 'resultados_assistant': resultados_assistant,'radiopedia_data': radiopedia_data } )

           
'''
        url = f"https://pubs.rsna.org/action/doSearch?field1=AllField&text1={texto}&publication=&Ppub=&AfterMonth=12&AfterYear=2015&BeforeMonth=1&BeforeYear=2023&sortBy=Earliest"

        driver.get(url)

        enlacesradiogr = []
        wait = WebDriverWait(driver, 60)
        elemento_radiogr = wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "clearfix.separator.search__item")))
        print(elemento_radiogr)

        for elemento in elemento_radiogr:
            enlace = elemento.find_element(By.TAG_NAME, "a")
            enlace_radiograh = enlace.get_attribute("href")
            title_radiograh = elemento.find_element(By.CLASS_NAME, "meta__title.meta__title__margin").text
            fecha_radiograh  = elemento.find_element(By.CLASS_NAME, "meta__epubDate").text


            enlacesradiogr.append({"title_radiograh": title_radiograh, "enlace_radiograh": enlace_radiograh,   "fecha_radiograh": fecha_radiograh})


'''