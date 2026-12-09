from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode, urljoin, urlsplit

import json
import logging
from inspect import iscoroutinefunction
import unicodedata
from pathlib import Path

from django.core.cache import cache
from hashlib import sha256
from django.apps import apps
from django.urls import reverse
from django.utils import timezone

import httpx
import requests
from urllib3.util.retry import Retry
from asgiref.sync import async_to_sync
from bs4 import BeautifulSoup
from django.shortcuts import redirect, render
from googletrans import Translator


logger = logging.getLogger(__name__)


def without_prefix(text, prefix):
    return text[len(prefix):] if text.startswith(prefix) else text


def buscadorrx(request):
    return render(request, "buscadorrx.html")


def search_source(name, url, selector, title_selector):
    source = {"name": name, "url": url, "items": []}
    try:
        response = requests.get(url, timeout=(2, 4))
        response.raise_for_status()
    except requests.RequestException as exc:
        source["http_status"] = exc.response.status_code if exc.response is not None else None
        source["unavailable"] = True
        return source
    soup = BeautifulSoup(response.content, "html.parser")
    if name == "Radiopaedia":
        soup = soup.select_one("#content") or soup
        error = soup.select_one(".text-danger")
        if error and "error performing your search" in error.get_text(" ", strip=True).lower():
            source["search_error"] = True
            source["unavailable"] = True
            return source
    seen = set()
    for node in soup.select(selector):
        link = node if node.name == "a" else node.select_one("a[href]")
        if not link or not link.get("href"):
            continue
        target = urljoin(url, link["href"])
        if without_prefix(urlsplit(target).netloc.lower(), "www.") != without_prefix(urlsplit(url).netloc.lower(), "www.") or urlsplit(target).scheme != "https":
            continue
        title = node.select_one(title_selector) if title_selector else link
        label = (title.get_text(" ", strip=True) if title else "") or link.get("title") or link.get_text(" ", strip=True)
        if label and target not in seen:
            seen.add(target)
            details = [el.get_text(" ", strip=True) for el in node.select(".authors, .published, .search-result-body")]
            source["items"].append({"url": target, "title": label, "details": " · ".join(details)})
    if name == "Radiopaedia":
        next_link = soup.select_one("a[rel~=next][href], .pagination .next a[href], .pagination a.next_page[href]")
        if next_link:
            source["has_next"] = True
    return source


def radiopaedia_articles(url, query, page):
    source = {"name": "Radiopaedia", "url": url, "items": []}
    key = "rx-crossref-v1-" + sha256(f"{query}:{page}".encode()).hexdigest()
    cached = cache.get(key)
    if cached is not None:
        return cached
    rows = 100
    offset = (page - 1) * rows
    params = {"query.title": query, "rows": rows, "offset": offset,
              "select": "title,resource,author"}
    try:
        with requests.Session() as session:
            retry = Retry(total=1, status_forcelist=(502, 503, 504), backoff_factor=0.5,
                          respect_retry_after_header=False)
            session.mount("https://", requests.adapters.HTTPAdapter(max_retries=retry))
            response = session.get("https://api.crossref.org/prefixes/10.53347/works",
                                   params=params, timeout=(4, 12))
        response.raise_for_status()
        data = response.json()["message"]
        records = data["items"]
    except (requests.RequestException, ValueError, KeyError, TypeError):
        source["unavailable"] = True
        return source
    seen = set()
    for record in records:
        target = record.get("resource", {}).get("primary", {}).get("URL", "")
        parsed = urlsplit(target)
        titles = record.get("title") or []
        if (parsed.hostname not in ("radiopaedia.org", "www.radiopaedia.org")
                or not parsed.path.startswith("/articles/") or not titles or parsed.path in seen):
            continue
        seen.add(parsed.path)
        authors = [" ".join(filter(None, (a.get("given"), a.get("family"))))
                   for a in record.get("author", [])[:3]]
        source["items"].append({"title": titles[0], "url": "https://radiopaedia.org" + parsed.path,
                                "details": ", ".join(filter(None, authors))})
    source["crossref"] = True
    source["has_next"] = bool(records) and offset + len(records) < data["total-results"]
    cache.set(key, source.copy(), 900)
    return source


def normalized(value):
    return "".join(char for char in unicodedata.normalize("NFD", value.casefold())
                   if not unicodedata.combining(char))


def local_matches(words):
    items = []
    for app, routes in (
        ("TC", {name: name for name in ("tcabdomen", "tctorax", "tcneuro", "tcotros", "fisicatc", "casotc", "signostc", "novedadestc")}),
        ("blog", {"Post": "blog", "caso": "caso", "fisica": "fisica", "musculo": "musculo", "otros": "otros", "pediatria": "pediatria"}),
    ):
        for model_name, route in routes.items():
            model = apps.get_model(app, model_name)
            for pk, title, subtitle in model.objects.filter(published__lte=timezone.now()).values_list("pk", "title", "subtitulo"):
                field = normalized(f"{title} {subtitle or ''}")
                if all(word in field for word in words):
                    items.append({"title": title, "url": reverse(f"{app}:{route}", args=[pk])})
    return items


GLOSSARY = {
        "artritis": "arthritis",
        "hepatocarcinoma": "hepatocellular carcinoma",
        "carcinoma hepatocelular": "hepatocellular carcinoma",
        "hcc": "hepatocellular carcinoma",
        "apendicitis": "appendicitis", "colecistitis": "cholecystitis",
        "infarto cerebral": "cerebral infarction", "ictus": "stroke",
        "esclerosis multiple": "multiple sclerosis", "glioma": "glioma",
        "glioblastoma": "glioblastoma", "pancreatitis": "pancreatitis",
        "tromboembolismo pulmonar": "pulmonary embolism",
        "cancer de mama": "breast cancer", "higado": "liver",
        "fractura": "fracture", "rodilla": "knee", "hombro": "shoulder",
    }

# Common diagnoses and anatomical modifiers can be combined without a network request.
DIAGNOSES = {"absceso": "abscess", "quiste": "cyst", "tumor": "tumor",
             "hematoma": "hematoma", "infarto": "infarction", "embolia": "embolism",
             "trombosis": "thrombosis", "edema": "edema", "fractura": "fracture",
             "aneurisma": "aneurysm", "hemorragia": "hemorrhage", "lesion": "lesion"}
LOCATIONS = {"hepatico": "hepatic", "hepatica": "hepatic", "higado": "liver",
             "cerebral": "brain", "renal": "renal", "pulmonar": "pulmonary",
             "esplenico": "splenic", "esplenica": "splenic", "epidural": "epidural",
             "subdural": "subdural", "pancreatico": "pancreatic", "pelvico": "pelvic",
             "perianal": "perianal", "periapendicular": "periappendiceal"}


async def traducir_async(query):
    """Abrir y cerrar el cliente de googletrans 4.0.2 en el mismo bucle de eventos."""
    async with Translator(timeout=httpx.Timeout(3), raise_exception=True) as cliente:
        return await cliente.translate(query, src="auto", dest="en")


def translate_query(query):
    key = " ".join(normalized(query).split())
    if key in GLOSSARY:
        return GLOSSARY[key]
    if key in GLOSSARY.values():
        return key
    noun, _, rest = key.partition(" ")
    # Correct a single extra keystroke only when it identifies one diagnosis.
    if noun not in DIAGNOSES:
        candidates = {noun[:i] + noun[i+1:] for i in range(len(noun))} & DIAGNOSES.keys()
        if len(candidates) == 1:
            noun = candidates.pop()
    location = without_prefix(without_prefix(rest, "del "), "de ")
    if noun in DIAGNOSES:
        if not rest:
            return DIAGNOSES[noun]
        if location in LOCATIONS:
            return f"{LOCATIONS[location]} {DIAGNOSES[noun]}"
    try:
        # La vista WSGI sigue siendo síncrona. El entorno histórico conserva el cliente anterior.
        if iscoroutinefunction(Translator.translate):
            result = async_to_sync(traducir_async)(query)
        else:
            result = Translator(timeout=httpx.Timeout(3), raise_exception=True).translate(query, src="auto", dest="en")
        if result.text and result.text.strip():
            return result.text.strip()
    except Exception:
        pass
    if len(query.encode("utf8")) <= 500:
        try:
            response = requests.get("https://api.mymemory.translated.net/get",
                                    params={"q": query, "langpair": "es|en"}, timeout=(2, 4))
            response.raise_for_status()
            data = response.json()
            if str(data.get("responseStatus")) == "200" and not data.get("quotaFinished"):
                translated = data.get("responseData", {}).get("translatedText")
                if isinstance(translated, str):
                    return translated.strip()
        except (requests.RequestException, ValueError, AttributeError):
            pass
    return ""


def resultadosbuscadorrx(request):
    query = request.GET.get("cuestt", "").strip()
    if not query:
        return redirect("/buscadorrx/")
    english = translate_query(query)
    try:
        page = max(1, int(request.GET.get("rp_page", 1)))
    except ValueError:
        page = 1
    sources = [
        ("SERAM", "https://piper.seram.es/piper/search?" + urlencode({"query": english}), ".obj_article_summary", ".title"),
        ("Radiopaedia", "https://radiopaedia.org/search?" + urlencode({"scope": "articles", "q": english, "page": page}), "a.search-result-article, a[href^='/articles/'], a[href^='https://radiopaedia.org/articles/']", ".search-result-title-text, h3, h4"),
        ("The Radiology Assistant", "https://radiologyassistant.nl/search?" + urlencode({"q": english}), "ul.list-none li a[href]", None),
    ]
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = []
        for source in sources if english else ():
            if source[0] == "Radiopaedia":
                futures.append(pool.submit(radiopaedia_articles, source[1], english, page))
            else:
                futures.append(pool.submit(search_source, *source))
        results = []
        for (name, url, _, _), future in zip(sources, futures):
            try:
                results.append(future.result())
            except Exception:
                logger.exception("Error consultando la fuente %s", name)
                results.append({"name": name, "url": url, "items": [], "unavailable": True})
    if not english:
        results = [{"name": name, "url": url, "items": []} for name, url, _, _ in sources]
    words = normalized(query).split()
    search_terms = [words]
    if english:
        search_terms.append(normalized(english).split())
    try:
        catalog = json.loads(Path(__file__).with_name("referencias.json").read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        logger.exception("No se pudo cargar referencias.json")
        catalog = []
    for source in results:
        if source["name"] == "Radiopaedia":
            source["previous"] = urlencode({"cuestt": query, "rp_page": page - 1}) if page > 1 else ""
            source["next"] = urlencode({"cuestt": query, "rp_page": page + 1}) if source.get("has_next") else ""
            source["page"] = page
        if source["items"] or source.get("crossref") or (source["name"] == "Radiopaedia" and page > 1):
            continue
        host = urlsplit(source["url"]).hostname
        source["items"] = [item for item in catalog if without_prefix(urlsplit(item["url"]).hostname, "www.") == without_prefix(host, "www.")
                           and any(all(word in normalized(item["title"] + " " + item["keywords"]) for word in terms)
                                   for terms in search_terms)]
        source["indexed"] = bool(source["items"])
    local = local_matches(words)
    return render(request, "resultadosbuscadorrx.html", {"english": english, "local": local, "sources": results, "query": query})
