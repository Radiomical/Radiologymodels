# Revisión para el primer commit — 7 de noviembre de 2026

## Versión elegida

La versión de `webpage` ya integra el diseño nuevo con los nombres `style.css`
y `main.js`. Se conservan los ajustes móviles posteriores al ZIP. Las aplicaciones
RM, TC, blog, placa, medicina, MAS, cuestionario, algoritmos, BUSCADORRX y AVANCE
siguen registradas y utilizadas: no se eliminan por el cambio de aspecto.

## Dependencias

El requirements antiguo no representaba el entorno local operativo. Se añade
django-plotly-dash, requests, beautifulsoup4 y googletrans; se fijan las versiones
compatibles de Dash, Plotly, Flask y Werkzeug. Django se alinea con la versión
4.2.11 que ya utilizaba el entorno local, sin cambiar a otra rama del framework.
Se conservan las versiones heredadas, no se certifica su seguridad actual.

`requirements-lock.txt` recoge 47 paquetes y sus versiones exactas. Se ha
instalado en un entorno Python 3.11.18 nuevo desde la caché disponible porque la
resolución DNS del acceso a PyPI estaba bloqueada. La instalación termina bien
y el comprobador de dependencias no encuentra conflictos. No se ha comprobado
una descarga nueva de PyPI ni la instalación en Linux.

PostgreSQL queda separado en `requirements-production.txt`: el controlador y la
conexión con la máquina virtual no han podido validarse en este entorno Windows.
No se ha desplegado ningún cambio ni se ha accedido a la base de producción.

## Estáticos y material sobrante

El inventario local inicial, sin `.DS_Store`, contiene 2614 archivos estáticos
(63553163 bytes). Las 34 plantillas tienen 30 referencias literales distintas,
todas existentes. El auditor recorre también las dependencias `url()` del CSS.

2584 archivos no tienen referencia literal desde esas plantillas o el CSS
alcanzable. Esa cifra NO identifica automáticamente archivos eliminables:
el editor y el administrador cargan recursos dinámicamente y el contenido de
la base de datos puede contener rutas adicionales.

Se excluyen del repositorio las copias generadas `static/admin/` (128 archivos)
y `static/ckeditor/` (1255 archivos), pero se mantienen físicamente en esta copia
local. Django instalado proporciona los recursos actuales del administrador;
los 1255 nombres de CKEditor están presentes en el paquete instalado. Las seis
rutas antiguas de fuentes/estilos de admin sin equivalente en Django actual
no tienen referencias directas en las plantillas del proyecto. Las copias
locales causaban advertencias de duplicados durante `collectstatic`.
También se excluyen una copia `.bkp` de una plantilla y los índices `Thumbs.db`.

`static/portalmedico/`, `static/assets/images/` y algunas imágenes de `static/img/`
son candidatos a revisión posterior con el contenido de producción. Se conservan
porque no hay evidencia suficiente para descartar referencias guardadas en BD.
`app2` sólo contiene cachés Python y no entra en Git. Tampoco entran entornos,
SQLite, `Media/`, `.local/`, `secrets/` ni el ZIP externo al repositorio.

Para repetir el inventario: `python scripts/audit_static.py`. Las cifras cambian
en un clon limpio porque las copias de admin y CKEditor no forman parte de Git.

## Correcciones y pruebas

- Se retira el token incrustado del portal y se usa una variable de entorno.
  Se limita la espera HTTP y se maneja la ausencia del token y el error de red.
  El token retirado debe revocarse y sustituirse antes del despliegue.
- Pensamiento ya no falla si un escrito no tiene imagen.
- Siete pruebas de integración pasan en el entorno recién instalado. Cubren
  17 rutas principales, 6 rutas de artículos con registros sintéticos, las
  referencias estáticas, 3 situaciones del portal y una URL inexistente.
- `django check` pasa y `makemigrations --check --dry-run` no detecta cambios.
- Se exporta el índice de Git a una carpeta independiente y se repiten allí las
  siete pruebas, el chequeo de Django, la comprobación de migraciones y el auditor
  estático, todos correctos. `collectstatic` reconstruye 2607 archivos desde esa
  copia limpia, con cero avisos de nombres duplicados.
- Revisión en Chrome de 13 rutas a 320, 390, 768 y 1440 píxeles: 52 combinaciones
  sin desbordamiento horizontal, errores JavaScript ni recursos locales fallidos.
  Se comprueba el consentimiento de cookies y las interacciones TI-RADS/O-RADS.
  El navegador recibe HTML real generado por Django y recursos locales mediante
  interceptación, porque la navegación HTTP a localhost estaba bloqueada.
  Las peticiones a proveedores externos se bloquean durante esta revisión.

Los servicios externos reales, los artículos e imágenes de producción y la
configuración de Nginx/Gunicorn requieren validación en la máquina virtual.
Las advertencias de Dash sobre `pkg_resources` corresponden al stack heredado.
