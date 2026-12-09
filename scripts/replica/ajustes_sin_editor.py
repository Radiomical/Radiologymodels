"""Configuración de ensayo con la biblioteca antigua desinstalada."""
from ajustes_ensayo import *

INSTALLED_APPS = [app for app in INSTALLED_APPS if app != "ckeditor"]
APPS_TIPTAP = ("TC", "blog", "cuestionario", "RM", "placa", "medicina", "MAS", "AVANCE")
TC_TIPTAP_LOCAL = FISICARM_TIPTAP_LOCAL = True
RESPALDOS_ARTICULOS = BASE_DIR / ".local" / "respaldos-articulos"
