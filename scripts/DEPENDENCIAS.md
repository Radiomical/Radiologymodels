# Dependencias del entorno paralelo · 8.5.3

## Alcance

`requirements-production.txt` fija 48 distribuciones con una huella SHA-256 por archivo para Linux x86_64, glibc 2.31 y CPython 3.12.16. Se instala en `~/webpage_nueva/entorno`. Los requisitos de desarrollo y de la réplica histórica siguen separados. El lote no contiene las tareas externas de cron, las credenciales, los medios ni el código de la web. No ejecutar el instalador en el entorno anterior.

## Decisiones de compatibilidad

- Django 5.2.20 LTS y el adaptador psycopg2-binary 2.9.13 mantienen la interfaz actual. Se utiliza una sola distribución de psycopg2. Las bibliotecas que incluye su rueda se actualizan con ella.
- Gunicorn 27.0.1 se probó en un proceso aislado. La unidad que atiende la web pública permanece intacta.
- El acceso con django-otp 1.8.0 requiere primero identificar al usuario y después enviar el dispositivo y el código. Las pruebas comprueban que el primer paso no crea una sesión autenticada. Conservar los dispositivos actuales.
- googletrans 4.0.2 utiliza un cliente asíncrono que se cierra al terminar la petición. El buscador conserva el glosario local, los resultados locales y los proveedores alternativos. Las pruebas sustituyen los servicios externos por respuestas sintéticas.
- django-plotly-dash 2.5.1 permite retirar el límite antiguo de Dash 2.9. Se fijan Dash 3.4.0 y Plotly 6.9.0. El módulo dpd-components 0.2.0 se construye a partir del código fuente de PyPI en un contenedor local sin red. Para reconstruir esa rueda se requiere la imagen histórica `radiologymodels-ensayo:django52` o reproducir su entorno de construcción. El programa rechaza una rueda distinta de la verificada.
- tzdata aporta los datos de zona horaria necesarios para Django aunque el sistema mínimo carezca de ellos. No se toca el gestor de paquetes de Ubuntu.
- Se excluyen django-ckeditor y django-js-asset. El ensayo usa el [adaptador de campos históricos](replica/campo_historico.py) y los [ajustes de la réplica](replica/ajustes_sin_editor.py). Las migraciones siguen importando `ckeditor.fields`. Antes de arrancar la candidata real hay que suministrar ese adaptador sin widgets, retirar la aplicación anterior de los ajustes y activar Tiptap en las aplicaciones previstas. Los ajustes de ensayo contienen valores temporales y deben quedar fuera de producción.

## Reconstrucción y ensayo desde PowerShell

Ejecutar desde `webpage` con Docker Desktop en modo Linux. El primer paso consulta únicamente metadatos de paquetes públicos en PyPI, descarga las ruedas necesarias y prepara el intérprete de la subfase 8.5.2. Comprueba los avisos no retirados para cada versión exacta. La consulta tiene fecha y alcance limitados. No cubre vulnerabilidades sin publicar, el sistema operativo ni todos los componentes JavaScript o nativos incluidos.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.preparar_dependencias
docker --context desktop-linux build --network=none --pull=false -t radiologymodels-ensayo:produccion853 -f scripts/replica/Dockerfile.produccion .local/deps853
.\.venv\Scripts\python.exe -B -m scripts.ensayar_produccion
.\.venv\Scripts\python.exe -B -m scripts.instalar_dependencias_vm --ensayar
```

Detenerse ante cualquier fallo. Usar las imágenes fijadas de los ensayos, el ZIP de diseño v1 y la ruta local de certificados de Azure CLI. `.local/deps853` es un caché privado y regenerable. El instalador solo incluye el archivo de requisitos y las ruedas enumeradas en él. No copiar a producción una imagen de ensayo.

La réplica levanta PostgreSQL 18.6 temporal, Nginx y Gunicorn en una red interna sin puertos publicados. Se ejecutan las migraciones únicamente en esa base desechable y se recogen los estáticos. Se comprueban pip, la carga de las aplicaciones, los cambios de modelo pendientes, los formularios, el acceso OTP, la navegación y los recursos. Se destruyen solo los contenedores y volúmenes del proyecto temporal con nombre aleatorio.

## Instalación en la VM

Una vez aprobada y probada la selección, usar el usuario y el servidor conocidos desde PowerShell. SSH solicita la contraseña en la terminal. Respetar cualquier aviso sobre la huella del servidor.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.instalar_dependencias_vm --instalar usuario@servidor
```

El instalador valida la ruta, el Python 3.12.16 del nuevo entorno y las huellas en origen y destino. Rechaza dependencias ajenas o versiones incompatibles previamente instaladas. Usa pip sin índice externo y comprueba el inventario completo. Al terminar compara la versión anterior de Python y los PID principales de Nginx y Gunicorn. No modifica la base, las unidades de servicio ni los archivos de la instalación activa.

La operación de pip no es atómica. Si falla, conservar la salida sin credenciales, inspeccionar el entorno nuevo y no activar ningún servicio. No borrar la carpeta original.

## Verificación manual en la sesión SSH

```bash
cd ~/webpage_nueva
entorno/bin/python -I -B -m pip --isolated --disable-pip-version-check check
entorno/bin/python -I -B -c "import django, gunicorn, sys; print(sys.version.split()[0], django.get_version(), gunicorn.__version__)"
~/webpage/appprojectenv/bin/python -V
systemctl is-active nginx gunicorn
```

Se esperan Python 3.12.16, Django 5.2.20 y Gunicorn 27.0.1 en el entorno nuevo. La web actual conserva Python 3.8.10 y ambos servicios activos. La carga de todas las aplicaciones se prueba en Docker hasta preparar los ajustes y el paquete de la candidata.
