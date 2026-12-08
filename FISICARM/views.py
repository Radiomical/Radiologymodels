from django.shortcuts import render


def inicio(request):
    """Muestra la portada pública sin depender de capítulos ya publicados."""
    return render(request, "fisicarm/inicio.html")
