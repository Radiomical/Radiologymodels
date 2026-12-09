# RadiologyModels

Proyecto Django con el diseño actual integrado en `templates/`, las plantillas
de cada aplicación, `static/assets/css/style.css` y `static/main.js`.
El ZIP de diseño es un respaldo externo, no una dependencia de esta versión.

## Instalación local

Usar Python 3.11. Las versiones fijadas corresponden al entorno heredado que se
ha validado; este trabajo no supone una actualización de seguridad del stack.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
New-Item -ItemType Directory -Force .local
.venv\Scripts\python.exe manage.py migrate --settings=Webb.settings_local
.venv\Scripts\python.exe manage.py runserver --settings=Webb.settings_local
```

En Linux, sustituir `.venv\Scripts\python.exe` por `.venv/bin/python`.
La instalación local usa SQLite dentro de `.local/` y no necesita PostgreSQL.
`requirements.txt` enumera las dependencias directas; `requirements-lock.txt`
fija también las transitivas de la instalación local validada en Windows.
La instalación en Linux y el adaptador PostgreSQL requieren validación adicional.

## Comprobaciones

```powershell
.venv\Scripts\python.exe -m django check --settings=Webb.settings_test
.venv\Scripts\python.exe -m django test --settings=Webb.settings_test
.venv\Scripts\python.exe -m django makemigrations --check --dry-run --settings=Webb.settings_test
.venv\Scripts\python.exe scripts/audit_static.py
.venv\Scripts\python.exe -m django collectstatic --noinput --settings=Webb.settings_local
```

Las pruebas usan una base de datos en memoria, datos sintéticos y llamadas
simuladas al portal. No envían correos ni consultan los servicios de terceros.
El buscador externo necesita conectividad y una comprobación adicional con sus
proveedores; su formulario sí está incluido en la prueba de páginas principales.

## Configuración de producción

Para el entorno paralelo Linux con Python 3.12.16, seguir la [guía de dependencias](scripts/DEPENDENCIAS.md). El archivo `requirements-production.txt` fija el lote completo con huellas para esa plataforma. Mantener el entorno de desarrollo y la instalación histórica separados.
Copiar `.env.example` a `secrets/.env` y completar los valores fuera de Git.
`manage.py` lee ese archivo; para Gunicorn, cargar las variables mediante el
servicio o su `EnvironmentFile` (la ruta histórica de `Webb/wsgi.py` es diferente).

El token del portal debe estar en `RADIOLOGYMODELS_PORTAL_TOKEN`. Se ha retirado
del código un token que estaba incrustado: revocarlo y generar uno nuevo en el
portal, y configurar ese nuevo valor antes de desplegar. Si falta el token o
hay un error de conexión, la página muestra que los casos no están disponibles.

El repositorio no incluye bases de datos, archivos subidos en `Media/`, secretos
ni entornos virtuales. Para reproducir el contenido de producción se necesitan
respaldos independientes de PostgreSQL y `Media/`.

Las copias locales `static/admin/` y `static/ckeditor/` se excluyen de Git porque
las proporcionan los paquetes instalados. En un clon nuevo, `collectstatic`
reconstruye esos recursos. No copiar el directorio local `static/` completo sobre
la máquina virtual sin revisar sus rutas de Nginx y `STATIC_ROOT`.

## Estado de la revisión

Ver `docs/revision-inicial.md` para los resultados y los límites de las pruebas.
