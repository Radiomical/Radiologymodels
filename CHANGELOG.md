# Registro de cambios de RadiologyModels

Este registro comienza con la preparación de Física RM. Las tareas previstas se consultan en [PLANS.md](PLANS.md) y el método de trabajo en [AGENTS.md](AGENTS.md).

## 2026-12-09 · Integración en main y documentación técnica

- Publicado el commit 45 `9d6539d` e integrada FISICA_RM en main por avance directo. Ambas ramas conservan el mismo historial de 45 commits desde `c269782`.
- Preparados fuera del repositorio el informe técnico editable y el registro Markdown con los 310 archivos afectados, 15 capítulos y 34 experimentos. Se documentan las dependencias de las copias y el retorno que impiden recomendar el borrado inmediato de la instalación anterior.

## 2026-12-09 · Continuidad de la web y organización de Media · 8.10

- Publicado el commit 44 `11571e0` en FISICA_RM. El [diagnóstico de Nginx](scripts/produccion/revisar_810.py) identificó un fallo aislado de negociación TLS. Se dejó sin cambios la incidencia conocida de placa.
- Completada la [transición reversible](scripts/produccion/transicion_810.py). Se trasladaron 1.361 archivos a `~/Media` sin cambios de contenido. Se detuvieron y deshabilitaron el Gunicorn anterior y su socket. Se conservaron el código, el entorno histórico y el enlace de compatibilidad.
- La revisión posterior confirmó cero escuchas en el socket antiguo y una en el nuevo. Nginx registró una conexión fallida al socket nuevo a las 19:54:05 UTC, sin repetición en la muestra posterior. Las comprobaciones HTTPS posteriores fueron satisfactorias.
- Los inventarios de web y configuración admiten el destino exacto de Media y rechazan enlaces imprevistos. Pasaron siete pruebas Linux en Docker y seis de configuración con datos sintéticos. El inventario completo de la VM y seis imágenes descargadas por HTTPS coincidieron con el ZIP original. La hoja compartida sigue pendiente de renovación en caché.
- Ampliado el [ensayo de recuperación](scripts/RECUPERACION.md#medios-independientes-y-retirada-reversible--810). Se restauró la copia existente en PostgreSQL desechable y se simularon los cambios editoriales. Pasaron las diez rutas generales y las 137 de la publicación. Sin nuevas copias de producción.

## 2026-12-09 · Caché y estabilidad tras publicar Física RM · 8.9.5 y 8.10.1

- Publicado el commit 43 `3675c9e` en FISICA_RM. Añadido el [control público](scripts/comprobar_publicacion.py) con comparación SHA-256. La hoja compartida sigue pendiente de caducidad natural. Sin purgas ni cambios de producción.
- Verificadas 15 páginas de capítulo, 34 de experimento, 88 figuras y 37 recursos propios. La VM confirmó los recuentos editoriales y cero migraciones pendientes. Pasaron 38 pruebas de Django y [tres pruebas del control](scripts/probar_publicacion.py).
- Ampliada la [auditoría](scripts/produccion/auditar_89.py) para contar capítulos según la fecha efectiva y clasificar hasta diez errores 5xx sin registrar URL ni parámetros. El único 500 observado corresponde a placa de abdomen. Quedan por aclarar su causa y un error de Nginx. Se conserva el entorno anterior.

## 2026-12-09 · Revisión de cron y organización de la VM

- Publicado el commit 42 `65a5230` en FISICA_RM. Desactivadas dos órdenes de las 02:00 UTC que apuntaban a scripts ausentes. Se verificaron la conservación del resto del crontab y el estado activo de cron.
- Documentadas las rutas en uso y el [flujo de publicación](PLANS.md#publicar-desde-el-administrador-de-producción). Pasaron dos pruebas de cron en Docker y 35 pruebas de Django. No se publicó contenido, se movieron archivos de la web ni se añadieron copias automáticas.

## 2026-12-09 · Observación y recuperación posterior al cambio 8.9

- Publicado el commit 41 `4c28243` en FISICA_RM. La web y el administrador responden con la versión nueva. Los 16 capítulos y 34 experimentos permanecen sin publicar y se localizaron las 89 figuras.
- Añadida una auditoría de solo lectura con recuentos de accesos y errores, servicios, recursos, tareas, OTP y negociación TLS del correo. No se envían mensajes ni datos del registro.
- [Copia y restauración en Docker](scripts/RECUPERACION.md#observación-y-recuperación-tras-la-activación--89) para la configuración activa, el código, los archivos privados, los medios compartidos y la base migrada. La copia previa se conserva.
- La copia real restaurada en Docker confirmó 74 tablas, 133 migraciones, 89 imágenes privadas legibles y 1.233 referencias sin ausencias. Pasaron diez rutas de aplicación. Se cotejaron las cuatro huellas SHA-256.
- Desde la activación hasta las 20:10:47 se clasificaron 213 respuestas sin errores 5xx. Se confirmó uso del segundo factor tras el cambio y no se detectaron migraciones pendientes.
- Se detectó una respuesta en caché con el CSS antiguo. El origen sirve la huella correcta. Pendiente volver a comprobar la URL habitual y revisar el primer ciclo de cron posterior a la activación.

## 2026-12-09 · Intervención continua 8.8.2–8.8.5

- Publicado el commit 40 `6c6dc5e` en FISICA_RM. Preparado el [procedimiento de transición y recuperación](scripts/RECUPERACION.md#ventana-continua-de-producción--882-a-885).
- Comprobadas las dos tareas de las 02:00 UTC, la configuración de correo y la existencia de segundo factor. La identidad de la base se verifica por DNS privado, destino TCP real, TLS, base y rol. El extremo interno que comunica PostgreSQL puede diferir del registro A.
- Ensayadas en PostgreSQL desechable las 28 migraciones, la conservación de las filas y los 40 valores históricos. Transferidos en el ensayo 16 capítulos, 1.088 bloques, 89 figuras y 34 fichas privadas.

- Completado el bloque en producción a las 19:57 de Madrid tras renovar y verificar las tres copias. La restauración previa confirmó 69 tablas, 105 migraciones y 93 tipos de contenido. Las 28 migraciones se confirmaron y los 16 capítulos y 34 fichas se importaron como privados con sus bloques y figuras.
- Se conmutó Nginx en lectura, se comprobó el retorno temporal y se abrió la edición con el servicio de Python 3.12. Verificados por HTTPS los recursos públicos, el formulario de acceso y la denegación de rutas privadas. Continúan disponibles la versión anterior y las dos tareas originales.

## 2026-12-09 · Gunicorn privado y estáticos 8.8.1

- Publicado el commit 39 `c05b1dc` en FISICA_RM. El instalador comprueba el código de la candidata, reconstruye el inventario de 1.442 estáticos en Docker y evita sustituir instalaciones existentes.
- El ensayo aislado rechazó un enlace y una huella incorrecta. Ante un fallo simulado recuperó grupo, modo, unidad y directorio de estáticos. Gunicorn respondió por su socket con una redirección HTTPS.
- La VM confirmó el nuevo Gunicorn privado activo sin arranque automático, el socket 301 y la lectura de 1.361 medios y 1.442 estáticos. Se ajustó solo la raíz de Media. Continúan los servicios originales con HTTPS 200. Sin cambio de tráfico ni migraciones reales.
- [Procedimiento de instalación, verificación y retorno](scripts/RECUPERACION.md#gunicorn-privado-y-estáticos--881).

## 2026-12-09 · Preparación privada y copias 8.7.5

- Publicado el commit 38 `6f09ee4` en FISICA_RM. El nuevo paquete combina los 1.572 archivos probados con diez incorporaciones. Se conserva la instalación anterior.
- Probadas dos instalaciones en Docker, el rechazo de cambios, los permisos por HTTPS y nueve casos de conmutación. Validada la candidata en la VM con 1.442 estáticos, OTP y edición en SQLite temporal. Nginx y Gunicorn originales conservaron sus procesos.
- Renovadas y cotejadas las copias de 4.190 archivos web y 32 de configuración. Restauración aislada de PostgreSQL con 69 tablas, 105 migraciones y 93 tipos de contenido. Las copias se realizaron con la web abierta.
- [Procedimiento de mantenimiento](scripts/RECUPERACION.md#preparación-de-la-ventana--875). Quedan pendientes la herencia de permisos de Media, las comprobaciones con los servicios instalados y la autorización de 8.8. No se ha migrado la base real ni abierto el tráfico a la candidata.

## 2026-12-09 · Compatibilidad de altas y permisos 8.7.4.1–8.7.4.2

- Publicado el commit 36 `1d4ebfa` y corregida la activación de la prueba de retorno en `f1ec1a3`. main continúa en `1d00865`.
- Ocho migraciones reversibles fijan el valor predeterminado histórico en PostgreSQL. Pasaron 40 altas antiguas y 40 nuevas sobre una copia real, incluida la comprobación de la procedencia. Se verificaron las escrituras de Dash en ambas versiones sin cambiar los tipos de las claves.
- Preparados los permisos de archivos y el complemento de Gunicorn. Se comprobó en Docker el acceso de Nginx al socket, a los estáticos y a los medios públicos y se rechazó el acceso a los archivos privados.
- No se instaló el nuevo lote ni se habilitaron escrituras en la VM. [Pruebas y condiciones para la activación](scripts/RECUPERACION.md).

## 2026-12-09 · Retorno sobre el esquema migrado 8.7.4

- Publicado y comprobado el commit 35 `ff6ceca` en FISICA_RM. main sigue en `1d00865`.
- Verificados la lectura desde Django 4.2, el retorno HTTPS y la integridad de las filas sobre la copia migrada. La creación antigua de entradas falla por la procedencia editorial obligatoria. Se ensayó un valor predeterminado en una tabla y se deshizo. El retorno requiere mantener cerrada la edición.
- Localizada la migración histórica de Dash en la VM y comprobadas sus claves y relación bigint frente a integer en ambos ORM. Se preservó el historial.
- Preparadas dos configuraciones de transición y una de operación normal para revisión. Sin instalación, cambio de tráfico ni escrituras en producción. [Guía de recuperación](scripts/RECUPERACION.md).

## 2026-12-09 · Ensayo local de migraciones y transferencia 8.7.1–8.7.3

- Publicado y verificado el commit 34 `830aa92` en FISICA_RM. Sin cambios en main.
- Restaurada la copia cifrada en PostgreSQL 18.6 temporal sin red. Se verificaron 20 migraciones, la conservación de 4.850 filas y la procedencia histórica de 726 registros. Las diez rutas respondieron correctamente y se localizaron las 1.144 referencias de archivos comprobadas.
- Transferidos a la copia 16 capítulos y 34 fichas en borrador. Coincidieron las vistas y 89 figuras. La reimportación no produjo cambios. Se conservaron las 70 tablas ajenas a Física RM.
- Se identificó una migración histórica de django-plotly-dash ausente en la distribución actual. Se conservó su registro para revisar el esquema antes de la activación.
- [Procedimiento local](scripts/RECUPERACION.md) y [resultados y límites](PLANS.md). No se modificaron la VM ni la base de producción.

## 2026-12-09 · Ensayo privado de las dos versiones 8.6

- Publicado y comprobado el commit 33 `ffaad00` en FISICA_RM. main sigue en `1d00865`.
- Instalados en paralelo 1.572 archivos de código y recursos de origen y 1.442 estáticos recopilados. Se usaron Nginx y Gunicorn privados, SQLite temporal y un túnel SSH. Sin cambios en la web pública, Ubuntu ni PostgreSQL de producción.
- Verificados el acceso con OTP, el guardado de texto, 34 simuladores visibles, la navegación móvil y de escritorio y el retorno a la original a través del proxy privado. Medidas y límites en [PLANS.md](PLANS.md).
- Ajustado el cierre del cliente SSH tras detectar una conexión pendiente del navegador. Se verificó el puerto libre y se probó la corrección con procesos locales. [Instrucciones para repetir el ensayo](scripts/RECUPERACION.md).

## 2026-12-09 · Preparación de la candidata 8.5.4

- Publicado y comprobado el commit 32 `9deafd0` en FISICA_RM. main no cambió.
- Nuevo paquete local con el buscador actualizado, los ajustes privados de Django, Tiptap y el campo de texto compatible con migraciones históricas. Se mantienen separados los secretos, estáticos recopilados, medios y borradores.
- Preparadas las carpetas privadas y la unidad de Gunicorn. El propietario confirmó su validación en la VM sin instalación ni arranque. Sin actualizaciones de Ubuntu, migraciones de producción ni activación de tráfico.
- Ensayo aislado del ZIP y el socket Unix. Se comprobaron permisos, 20 aplicaciones, 124 migraciones leídas, recursos de edición y respuestas 301, 200 y 400. HSTS pendiente de revisión antes de publicar. Pasaron 101 pruebas Django, 52 JavaScript y nueve pruebas de conmutación simulada.

## 2026-12-09 · Dependencias del entorno paralelo 8.5.3

- Fijadas 48 distribuciones Linux con SHA-256 en requirements-production.txt. Añadidos el verificador de PyPI, la réplica de compatibilidad, la instalación sin índice por SSH y la [guía de dependencias](scripts/DEPENDENCIAS.md).
- Adaptado el buscador a los clientes síncrono y asíncrono de googletrans. Actualizados los ensayos OTP para verificar la selección del dispositivo sin omitir el segundo factor. Incorporado tzdata al entorno Python.
- En Docker pasaron 101 pruebas con una omisión histórica y 17 comprobaciones HTTP. En desarrollo pasaron 101 pruebas Django y 52 JavaScript.
- El propietario confirmó en la VM las 48 versiones de la instalación paralela y la continuidad de los procesos principales. Ubuntu y la aplicación activa permanecen sin cambios. Pendientes los ajustes de 8.5.4 y la revisión del commit 32.

## 2026-12-09 · Inicio de la subfase 8.5

- Publicado el commit 31 `70cd584` en FISICA_RM. Se conservó la visibilidad pública por decisión del propietario. main continúa en `1d00865`.
- Preparado el instalador paralelo de CPython 3.12.16 de Astral con verificación de huella, entorno independiente y comprobación de los servicios existentes. Ensayo en Ubuntu 20.04 sin red. Se rechazaron el destino ocupado y el archivo manipulado.
- Se corrigió la ruta de certificados para el Python portátil y se comprobó en un ensayo adicional con servicios simulados. El propietario ejecutó el instalador por SSH y confirmó el resultado de la comprobación en la VM. El entorno de Python 3.12.16 está creado junto al original, sin instalar todavía las dependencias de la aplicación ni dirigir tráfico hacia la candidata.

## 2026-12-09 · Cierre de la protección local 8.2

- Completados el túnel SSH, la descarga cifrada de PostgreSQL 18.6 y el ensayo de restauración en Docker sin red. Se verificaron la huella SHA-256 y los resultados guardados en el informe local.
- El ensayo confirmó 69 tablas en public, 105 registros de migraciones y 93 tipos de contenido. Queda validar la recuperación conjunta de la aplicación y sus medios antes del despliegue. Copias privadas fuera de Git.

## 2026-12-09 · DNS privado de PostgreSQL 8.2.1

- La VM confirmó conexión TLS a PostgreSQL 18.6 mediante un nombre privado de siete etiquetas. El formato anterior solo admitía cinco. Se comprobó la zona vinculada y su registro A en Azure mediante consultas de lectura.
- El descargador contrasta el registro exacto y exige que ambos nombres resuelvan a la dirección inventariada desde la VM. Utiliza el nombre oficial para SSH y TLS. Pruebas sintéticas con DNS coincidente, registros incorrectos y resolución discordante. Pendiente el reintento real.

## 2026-12-09 · Comprobación del destino de PostgreSQL 8.2.1

- Se detectó el rechazo del valor de DB_HOST al leer la copia cifrada. El valor real queda privado. Se normalizan variantes del nombre DNS y, si el lector no obtiene un nombre utilizable, se consulta el inventario de Azure en modo lectura.
- El túnel comprueba el nombre de servidor y las huellas de base y usuario de la configuración WSGI antes de lanzar pg_dump. Se rechazan destinos discordantes y consultas ambiguas. Ensayados la expansión de variables, los casos de rechazo y la restauración sintética. Pendiente la descarga real.

## 2026-12-09 · Copia lógica de PostgreSQL 8.2.1–8.2.3

- Preparado el descargador por túnel SSH con comprobación TLS, cifrado en flujo, SHA-256 y ensayo automático de restauración sin red. Sin instalación en la VM ni creación de recursos en Azure.
- Comprobadas la lectura de la configuración sintética, una copia TLS local con PostgreSQL 18.6 y la restauración de tres tablas. Se rechazaron la contraseña incorrecta y la alteración del archivo. Pendiente la descarga autenticada de producción.

## 2026-12-09 · Protección local complementaria 8.1 y 8.2

- Se opta por conservar la instalación existente y preparar la reconstrucción sin contratar recursos nuevos.
- Añadidos el inventario privado por SSH, el cifrado autenticado en Windows y la verificación o recuperación sin sobrescribir archivos. La guía recoge cómo conservar la frase y revisar omisiones.
- Seis pruebas con datos sintéticos superadas y verificación de una transferencia simulada de Linux con Python 3.8 a Windows. El propietario completó la descarga por SSH. Se contrastaron el informe de 32 archivos sin omisiones y el SHA-256 de la copia cifrada.
- Auditoría renovada. Nginx, Gunicorn y su socket están activos y las tres comprobaciones HTTPS locales devolvieron 200. Pendiente revisar los permisos de los .env antes de modificar el entorno.
- Ensayo aislado con pg_dump y pg_restore 18.6 y dos tablas sintéticas. La consulta de las tablas relacionadas coincidió tras la recuperación. Sin conexión a los datos de producción ni cambios en la VM.

## 2026-12-09 · Preparación 8.1–8.4 e integración del commit 30

- Publicado el ensayo 7.9 en `1d00865`. Integrados los 30 commits en main y verificadas las dos etiquetas de código en GitHub. Sin despliegue.
- Comparadas la copia privada de la VM, la antigua rama principal y la reconstrucción con diseño v1. Revisadas las copias de Azure sin crear recursos.
- Preparados el generador del paquete, el conmutador de Nginx, nueve pruebas aisladas y la [guía de recuperación](scripts/RECUPERACION.md). El constructor de la réplica admite fijar la revisión de Física RM.
- Pasaron 98 pruebas Django y 52 JavaScript. Sigue el aviso de paginación sin orden explícito en cuestionario. Paquete comprobado con ajustes de ensayo. Pendientes la comprobación SSH actualizada y la protección integral de Azure. Herramientas incluidas en el commit 31 tras completar las comprobaciones de protección local.

## 2026-12-09 · Ensayo conjunto 7.9

- Se publicó y verificó el commit 29 `2c3ef98` en `FISICA_RM`. El [ensayo 7.9](PLANS.md#ensayo-conjunto-de-despliegue-y-recuperación-79) queda para el commit 30.
- Se actualizó una reproducción de la web histórica a Python 3.12.16 y Django 5.2.20 en una base restaurada, sin CKEditor 4. Se validaron la transferencia de 16 capítulos y 89 figuras y el acceso privado. Pasaron 98 pruebas y se omitió el caso conocido de Pensamiento sin imagen.
- Tras alterar un artículo sintético y su imagen se restauró la versión anterior en una tercera réplica. Coincidieron 69 tablas, 376 filas, secuencias, 2.609 estáticos, dos medios, 16 rutas y 18 capturas. Se añadió un informe interactivo local. No se tocó producción ni se inició la fase 8.

## 2026-12-09 · Extensión de Tiptap y retirada de CKEditor en réplica aprobadas

- Publicado y verificado el commit 28 `d64b137` en `FISICA_RM`. El [bloque hasta 7.8.3.6](PLANS.md#extensión-local-y-ensayo-sin-ckeditor-783551-a-7836) se deja para el commit 29.
- Se activaron en local 40 formularios de ocho aplicaciones con 165 editores. Ocho migraciones añaden el origen a 39 modelos. Se verificaron la copia SQLite y los valores anteriores de 72 tablas. Las 91 entradas históricas siguen protegidas.
- Se añadieron color, tamaño y sangría, comprobación de relaciones y archivos adicionales y respaldo privado por bloques. En memoria pasaron la evaluación completa 41 de 91 entradas, frente a las 29 iniciales. La conversión voluntaria sigue limitada a Física TC.
- Pasaron 98 pruebas en cada motor habitual. En la réplica de Django 5.2 sin paquetes ni estáticos de CKEditor pasaron 98 y se omitió el caso conocido de Pensamiento sin imagen. Sin desinstalación en el entorno habitual, despliegue ni cambios en Azure.

## 2026-12-09 · Evaluación de Tiptap por aplicación aprobada

- Se publicó y verificó el commit 27 `bf2c548` en `FISICA_RM`. La [evaluación 7.8.3.5.5](PLANS.md#evaluación-de-la-extensión-por-modelo-78355) queda pendiente del commit 28.
- Se probaron 165 campos en 40 formularios temporales con altas y reaperturas sintéticas. De 91 entradas históricas, 32 pasaron la adaptación de todos sus textos y 29 también los controles de recursos y relaciones. Se generó un informe local filtrable por aplicación.
- Pasaron las 94 pruebas en SQLite. El ensayo mantuvo intacta la base local. Sin activaciones nuevas, migraciones ni conversiones persistentes.

## 2026-12-09 · Conversión voluntaria de Física TC aprobada

- Publicado y verificado el commit 26 `75b361c` en `FISICA_RM`. La [subfase 7.8.3.5.4](PLANS.md#conversión-voluntaria-de-física-tc-78354) queda en local antes del commit 27.
- Comparación individual de ambos textos, estilos, archivos y enlaces. Confirmación firmada, copia privada, control de cambios y restauración del HTML original con conservación de metadatos actuales.
- Se aplicó 0014 en SQLite local tras verificar el respaldo. Las cinco entradas siguen intactas. En memoria se convirtieron y restauraron las cinco, con nueve textos editables y recuperación exacta. Pasaron 94 pruebas en SQLite y 94 en PostgreSQL 18.6 desechable.

## 2026-12-09 · Piloto local de Física de TC aprobado

- Publicado y verificado el commit 25 `1367af6` en `FISICA_RM`. Las subfases 7.8.3.5.1 a 7.8.3.5.3 quedan en local para el commit 26.
- Dos editores Tiptap independientes en altas y reaperturas de Física de TC. Validación de títulos, formatos y enlaces. Corregida la búsqueda del administrador para consultar los dos campos reales.
- Migración local 0013 con respaldo previo. Se conservaron las cinco entradas y las nueve huellas de contenido. Consulta histórica sin editor y escritura limitada a los metadatos cambiados.
- Pasaron 87 pruebas en SQLite y 87 en PostgreSQL 18.6 desechable. Chrome comprobó el editor en escritorio y móvil. Se validaron 902 bloques de RM. Véanse las [pruebas y los límites del piloto](PLANS.md#piloto-local-de-física-de-tc-78351-a-78353).

## 2026-12-09 · Estrategia de edición histórica 7.8.3.5 aprobada

- Se verificó el vigesimocuarto commit `accd184` en la rama remota `FISICA_RM`. La [estrategia de transición](PLANS.md#estrategia-para-las-aplicaciones-históricas-7835) propone empezar por Física de TC, con altas en Tiptap y conservación explícita del HTML histórico.
- Se probaron en memoria 91 cambios de título con reversión y sin alterar el HTML. Entre 303 valores históricos, el perfil de texto de Física RM se abrió visualmente en 65. De estos, 22 cambiaron de representación al serializar y 17 presentaron diferencias de estilo. Los otros 238 quedaron en modo de código. El formulario sintético de ocho campos activó un solo editor.
- No se modificaron los formularios de las aplicaciones históricas, los modelos, las migraciones ni los artículos. El piloto requiere revisión y autorización.

## 2026-12-09 · Tiptap en Física RM aprobado en local

- Se verificó el vigesimotercer commit `3e164ed` en la rama remota `FISICA_RM`. El [piloto local](PLANS.md#piloto-local-de-tiptap-en-física-rm) incorpora Tiptap 3.35.2 autoalojado en texto, bibliografía, epígrafes y tablas. Las otras ocho aplicaciones conservan sus formularios y contenidos.
- Se mantiene el HTML original sin cambios de edición, con área de texto de respaldo, pegado en texto plano y validación de fórmulas en Django. No hay migraciones. Se incluyen fuentes, dependencias fijadas, archivos estáticos y licencias.
- Chrome revisó 902 bloques y Django validó 902 inserciones en memoria. Se ensayaron tres altas y cuatro ediciones con reapertura. Pasaron 82 pruebas Django locales y 52 numéricas. La réplica con Django 5.2 mantuvo la omisión histórica de Pensamiento sin imagen.

## 2026-12-09 · Auditoría de CKEditor 7.8.3 y elección de Tiptap

- Se verificó el vigesimosegundo commit `951c959` en la rama remota `FISICA_RM`. La [auditoría del editor](PLANS.md#auditoría-del-editor-783) identifica 169 campos en ocho aplicaciones, 40 migraciones dependientes del paquete y 902 bloques que usan el widget local en Física RM.
- El validador conservó los 952 contenidos de formulario en memoria. Rechazó la pérdida simulada de un marcador en cada uno de los 146 bloques con fórmulas insertadas y el envoltorio de CKEditor 5 simulado en las 32 tablas.
- El autor eligió Tiptap abierto y autoalojado para comenzar en Física RM. Se conservarán las entradas antiguas y se estudiará su conversión individual más adelante.

## 2026-12-09 · Integración 7.8.1 y comprobaciones 7.8.2 aprobadas

- Se verificó el vigesimoprimer commit `280b0ef` en la rama remota `FISICA_RM`. El [ensayo integrado](PLANS.md#integración-y-verificación-de-física-rm-781-y-782) incorpora la rama a Python 3.12.16, Django 5.2.20 y PostgreSQL 18.6 con `--fisica`. La base editorial se copia en memoria y los medios de destino quedan fuera de Nginx.
- El ZIP reexportado fue idéntico. La segunda aplicación no produjo cambios. Se comprobaron 1.138 huellas, 69 tablas ajenas intactas y 80 estáticos. Coincidieron con el origen los artículos y figuras obtenidos con OTP. El original de SQLite y los medios locales conservaron sus huellas.
- A 390 y 1.440 px se verificaron los 16 capítulos, 89 figuras, 418 elementos MathML y 35 paneles de 34 módulos distintos. Los 1.088 bloques incluyen 50 bloques específicos de ecuación. El resto de las expresiones puede aparecer dentro del texto.
- En la réplica pasaron 82 de 83 pruebas. La omisión reproduce el fallo histórico de Pensamiento sin imagen. Las 142 rutas privadas devolvieron 404 sin autenticación. Pasaron 17 comprobaciones HTTP generales y 20 de navegador público. En desarrollo pasaron 82 pruebas Django y 52 de cálculo. La decisión sobre CKEditor queda pendiente para 7.8.3.

## 2026-12-09 · Comparación de Django 7.7 aprobada

- Se verificó el vigésimo commit `5e717c5` en la rama remota `FISICA_RM`. El [ensayo 7.7](PLANS.md#comparación-de-django-77) compara Django 4.2.11 y 5.2.20 sobre Python 3.12.16 con `--comparar-django`. Solo cambian Django y asgiref. Se conserva la referencia de Python 3.8.10.
- En una prueba adicional Django 5.2.20 abrió una base PostgreSQL 18.6 temporal creada con Django 4.2.11 sin migraciones pendientes y conservó la entrada sintética. El entorno de desarrollo mantuvo 82 pruebas Django, 52 de cálculo y 36 comprobaciones de navegador correctas.
- La primera comparación detectó seis píxeles distintos en el fondo del aviso de cookies de móvil. Se desactivó la aceleración gráfica de Chrome solo en las réplicas para repetir la comparación de PNG completos.

- En la repetición coincidieron las 16 respuestas HTTP y los 18 pares de PNG. Pasaron 15 pruebas Django por variante. La prueba de Pensamiento sin imagen volvió a reproducir el error histórico y quedó marcada como omitida. Sin migraciones por generar.

## 2026-12-09 · Comparación de Python 7.6 aprobada

- Se verificó el decimonoveno commit `aafcecb` en la rama remota `FISICA_RM`. El [ensayo 7.6](PLANS.md#comparación-de-python-76) compara la misma web histórica con Python 3.8.10 y 3.12.16, Django 4.2.11 y PostgreSQL 18.6. Se ajustaron cuatro versiones de paquetes y se omitió un paquete de compatibilidad para 3.12.
- Las dos réplicas coincidieron en 16 respuestas HTTP y 18 pares de capturas con fotogramas fijos del GIF y el vídeo. Pasaron 15 pruebas Django por versión y se reprodujo la misma incidencia de Pensamiento sin imagen, registrada como omisión.
- En el entorno local habitual pasaron las 82 pruebas de Django, las 52 de cálculo y las 36 comprobaciones de navegador. Sin cambios de migraciones. Se verificó que el comparador detecta diferencias simuladas en rutas, capturas y pruebas omitidas.

## 2026-12-09 · Réplica histórica 7.5 aprobada

- Se verificó el decimoctavo commit `aeba020` en la rama remota `FISICA_RM`. La [réplica aislada](PLANS.md#réplica-aislada-y-copia-de-archivos-75) usa Linux, Python 3.8.10, Django 4.2.11, Gunicorn, Nginx y PostgreSQL 18.6. Se adaptó el verificador de estáticos a Python 3.8.
- Se creó fuera de Git una copia puntual de 4.190 archivos de la VM. La extracción temporal en Linux y las huellas SHA-256 confirmaron la integridad de todos los archivos. La copia contiene código sensible y no sustituye un respaldo de PostgreSQL o del sistema.
- Pasaron 16 comprobaciones HTTP y 15 pruebas Django en la réplica. Una prueba quedó marcada como omitida al reproducir el fallo conocido de Pensamiento sin imagen. Continúa pendiente la recuperación conjunta antes del despliegue.

## 2026-12-09 · Referencia de regresión 7.4 aprobada

- Se añadieron ocho pruebas de navegación histórica, búsqueda, contacto y administración con OTP, imagen y texto enriquecido. Pasaron 82 pruebas en cada motor (SQLite y PostgreSQL 18.6) y 52 de cálculo. La reimportación dejó intactos el origen y las demás aplicaciones.
- Se generaron dos galerías locales y 48 comprobaciones de Chrome en móvil y escritorio. Las [notas de 7.4](PLANS.md#regresión-y-referencia-visual-74) incluyen los límites y tres incidencias locales anteriores a cualquier actualización.
- Se amplió el diagnóstico de la VM para comparar configuraciones sin revelar valores y detectar importaciones explícitas y tareas de usuario. No se han cambiado las dependencias del proyecto ni los servicios de producción.

## 2026-12-09 · Auditoría 7.3 aprobada con riesgos abiertos

- Se verificó el decimoséptimo commit `0558028` en GitHub en `FISICA_RM`. La [auditoría 7.3](PLANS.md#auditoría-de-la-vm-73) recoge las diferencias entre los estáticos públicos y el repositorio.
- El autor confirmó por SSH la carpeta de Gunicorn sin repositorio Git, las rutas de Nginx y los permisos de los recursos públicos. Las huellas de la plantilla de la VM y de los dos recursos públicos versionados coinciden con el ZIP del diseño v1.
- Se preparó un [diagnóstico de solo lectura](scripts/auditar_vm.py) probado en Ubuntu local. El entorno de la VM apunta a Python 3.8 y nueve versiones de dependencias locales excluyen 3.8.10. Se plantea conservar un entorno activo compartido por todas las aplicaciones.
- Desde `manage.py` se confirmó PostgreSQL 18.6 en Azure. La unidad de Gunicorn usa el entorno previsto. Los dos archivos de configuración coinciden en servidor, base y usuario. Hay dos tareas de usuario relacionadas con el proyecto.
- Se verificaron siete copias completas automáticas de PostgreSQL con siete días de retención. No se acreditaron copias del disco de la VM ni una restauración conjunta. El disco está configurado para eliminarse con la máquina. Se documentó la recuperación pendiente sin modificar Azure.
- Se corrigió el aviso del diagnóstico local que omitía el prefijo de `location` al interpretar `root` en Nginx. Pasaron diez casos de rutas en Linux. No se ha desplegado ni fusionado la rama.
- Se compararon 102 paquetes de la VM con los 47 locales. Coinciden 29 versiones, difieren 18 y 55 paquetes solo figuran en la VM. Se repitieron con éxito 74 pruebas Django y 52 de cálculo en el entorno local actual. Se propuso ensayar Python 3.12 y Django 5.2 LTS por separado en una copia aislada. No se han cambiado dependencias.

## 2026-12-09 · Ensayo con PostgreSQL y estáticos 7.2 aprobado

- Se verificó el decimosexto commit `4c72c1d` en la rama remota `FISICA_RM`. El [ensayo aislado 7.2](PLANS.md#ensayo-aislado-72) se ejecutó sobre PostgreSQL 16.16 local.
- Se añadió [un verificador reproducible](scripts/verificar_postgresql.py) de migraciones, bloqueo concurrente, importación, repetición y distribución de estáticos. Coincidieron 1.138 huellas, las vistas y 89 figuras. Se comprobaron 80 archivos estáticos y 34 módulos.
- Se adaptó el inventario de tablas a los dos motores y se corrigió el doble cierre de respuestas de imagen en las pruebas. Pasaron las 74 pruebas de Django en cada motor y las 52 de cálculo. La base editorial y sus imágenes se conservaron intactas.
- Queda para 7.3 revisar las rutas de estáticos de la VM. No se modificaron los ajustes de producción ni las dependencias de la aplicación.

## 2026-12-09 · Auditoría local 7.1 aprobada

- Se verificó el decimoquinto commit `d36e980` en la rama remota `FISICA_RM`. El autor revisó y aprobó la [auditoría local](PLANS.md#auditoría-local-71).
- Se limitó el widget clásico de Física RM a la configuración local y de pruebas por decisión del autor. Se conserva la edición validada mediante un área de texto en las demás configuraciones. Quedan pendientes la licencia y la actualización de las dependencias sin soporte antes del despliegue.
- Se corrigieron 88 enlaces vacíos duplicados al presentar las referencias del Word. Las fórmulas anchas admiten desplazamiento por teclado. E01 vuelve a TE/2 antes del pulso al reiniciar. No se cambiaron los datos del Word ni las ecuaciones físicas.
- Pasaron 74 pruebas de Django y 52 de cálculo, el ensayo integral de transferencia y la revisión automatizada de 52 páginas en tres anchuras. No se añadió ninguna dependencia a la aplicación.

## 2026-12-09 · Verificación integral de la transferencia aprobada

- Se verificó el decimocuarto commit `df2dd7d` en la rama remota `FISICA_RM`. El autor aprobó la [subfase 6.5](PLANS.md#verificación-integral-de-la-transferencia) y cerró la fase 6.
- Se añadió un [ensayo reproducible](scripts/verificar_transferencia.py) de exportación, aplicación, segunda aplicación y reexportación. Los 16 artículos, 89 figuras y módulos coincidieron tras comprobar las diferencias de visibilidad previstas. El ZIP reexportado era idéntico al original.
- Se verificó la integridad de SQLite y de sus relaciones. La segunda aplicación conservó la base y los archivos sin crear otro respaldo. En una réplica adicional permanecieron intactas 504 filas de 69 tablas de otras aplicaciones, incluidas las 58 entradas de TC.
- Se añadieron dos [pruebas de regresión](FISICARM/test_aplicacion.py) sobre reimportación, compatibilidad con RM y protección OTP. Pasaron 71 pruebas Django y 51 de cálculo. La base editorial sigue sin migrar. PostgreSQL y el despliegue no formaron parte del ensayo.

## 2026-12-09 · Aplicación y recuperación de Física RM aprobadas

- Se verificó el decimotercer commit `b93de02` en la rama remota `FISICA_RM`. El autor revisó y aprobó la [subfase 6.4](PLANS.md#cómo-revisar-64-sin-cambiar-la-sqlite-editorial).
- Se incorporaron la migración 0009, la revisión vinculada al paquete y al destino, la escritura transaccional, los respaldos privados y la retirada de archivos nuevos tras un fallo controlado. La simulación sigue disponible antes de migrar.
- En SQLite temporal se interrumpió la importación tras copiar las 11 imágenes de los capítulos 3 y 8. Se verificó la reversión y el reintento creó 2 borradores y 157 bloques, reutilizó 6 fichas y confirmó 165 huellas. Los 92 archivos comprobados en el origen permanecieron intactos.
- Pasaron 69 pruebas Django y 51 de cálculo. La SQLite editorial y Azure no se migraron. Quedan pendientes 6.5 y las validaciones de la fase 7.

## 2026-12-09 · Simulación de importación aprobada

- Se verificó en GitHub el duodécimo commit `effe0b4` de la rama `FISICA_RM`. La [subfase 6.3](PLANS.md#cómo-simular-una-importación) añade `importar_fisicarm --simular`. El comando comprueba el paquete, compara registros por UUID y avisa de conflictos sin aplicar cambios.
- El exportador y el simulador comparten los campos editoriales y el cálculo de las referencias de imagen. Los dos ZIP revisados se reprodujeron byte por byte. Una comprobación temporal de los 16 capítulos, 1088 bloques y 34 fichas permitió conservar los 12 separadores horizontales del Word.
- Se probaron los dos paquetes en SQLite en memoria recién migrada y sobre una copia de la base local. Cada simulación realizó tres consultas SELECT. Se compararon el contenido de ambas bases de ensayo antes y después y las huellas de 92 archivos locales, sin diferencias.
- Pasaron 60 pruebas de Django, incluidas 11 de [simulación](FISICARM/test_simulacion.py), y 51 de cálculo. No hay migraciones pendientes de generar. Quedan fuera de este bloque la aplicación de cambios, la recuperación y las pruebas con PostgreSQL y Azure.

## 2026-12-09 · Exportación selectiva de Física RM aprobada

- Se implementaron 6.1 y 6.2 en la rama `FISICA_RM`. El comando `exportar_fisicarm` genera un ZIP de datos con manifiesto v1, relaciones por UUID, contenido editorial y figuras PNG o JPEG. Se adaptó el uso de SHA-256 de la herramienta de TC. El código de ejecución permanece en Django.
- Se probó la [exportación](PLANS.md#cómo-repetir-la-exportación-local) en una copia aislada. El paquete del capítulo 3 contiene 33 bloques y el de los capítulos 3 y 8 contiene 157, con 6 fichas y 11 figuras. La ficha de eco de espín conserva sus dos vínculos.
- Pasaron 49 pruebas de Django, incluidas 8 [pruebas del exportador](FISICARM/test_transferencia.py), y 51 de cálculo. Django no detectó cambios de modelo ni errores de configuración en pruebas.
- El undécimo commit `d3444f5` está en GitHub. El autor revisó los paquetes y el código y aprobó las subfases 6.1 y 6.2. No se conectó con Azure ni se modificó producción.

## 2026-12-09 · E22–E33 aprobados y planificación de la fase 6

- Se subieron los commits `642fccb` y `b69a8ae` a la rama `FISICA_RM` de GitHub.
- Se completaron las 33 actividades del catálogo. La relajación inicial eleva el total local a 34 fichas. La [guía de revisión](EXPERIMENTOS.md) recoge los doce ejercicios nuevos y sus límites.
- La migración 0008 crea doce fichas en borrador. Tras verificar la copia de SQLite se activaron en local y se añadió un vínculo por ficha. Se conservaron los 1076 bloques anteriores, con 1088 en total y 16 capítulos en borrador.
- Pasaron 51 pruebas de cálculo y 41 de Django. Se verificaron las doce fichas, las seis vistas previas y las instancias duplicadas en Chrome a 320, 375 y 1280 píxeles.
- El autor aprobó E22–E33 y se cerró la ampliación local de la fase 5. Se planificó la transferencia selectiva en [PLANS.md](PLANS.md) con un ensayo de los capítulos 3 y 8. La implementación y el traslado de contenidos siguen pendientes.

## 2026-12-09 · E12–E21 aprobados

- Se creó el noveno commit local `642fccb` para E02–E11.
- Se incorporaron diez simuladores con cálculos en el navegador, ejercicios, límites y pruebas. E14 reutiliza la transformada 2D de E07. Los módulos de fase comparten la suma de nueve vectores. No se añadieron dependencias.
- La migración 0007 crea las fichas en borrador. Tras verificar la copia de SQLite se activaron en local y se insertó un bloque por ficha en su capítulo principal. Se conservaron los 1066 bloques anteriores, con 1076 en total y 16 capítulos en borrador.
- Pasaron 40 pruebas Django y 36 de Node. Se revisaron las fichas del laboratorio, las vistas protegidas y las instancias repetidas en Chrome a 320, 375 y 1280 px. El autor revisó y aprobó E12–E21 para el décimo commit.

## 2026-12-09 · Revisión de E02–E11

- El propietario revisó y aprobó las diez actividades para el noveno commit de `FISICA_RM`.

## 2026-12-08 · Diez experimentos nuevos en local

- Se publicó el octavo commit `844f134` y se verificó la rama `FISICA_RM` en GitHub.
- Se añadieron E02–E11 al [catálogo](EXPERIMENTOS.md) con cálculos locales, gráficas, ejemplos reproducibles y explicaciones del modelo. E02 y E07 comparten la transformada de Fourier. Los controles de cada instancia son independientes.
- La migración 0006 crea diez fichas en borrador. Tras verificar la copia de SQLite se activaron en local y se añadió una asociación por ficha en su capítulo principal. Se conservaron los 1056 bloques anteriores y los 16 capítulos siguen en borrador.
- Pasaron 40 pruebas de Django y 24 de Node. En Chrome se comprobaron el laboratorio, las siete vistas previas y una página con dos instancias por actividad a 320, 375 y 1280 px.

## 2026-12-08 · Eco de espín y T2*

- Se publicó y verificó el séptimo commit `59ce8ec` en la rama `FISICA_RM` de GitHub.
- Se incorporó E01 al laboratorio con animación, pausas a ambos lados del pulso, acceso directo al eco y controles de TE, T2 y dispersión. Los nueve vectores y las dos curvas se calculan en el navegador.
- Se aplicó la migración 0005 tras comprobar la copia de SQLite. La ficha se activó solo en local y se enlazó en los borradores 3 y 8 sin cambiar su texto ni sus figuras.
- Pasaron 37 pruebas Django y 9 de cálculo en Node. Se comprobó en Chrome el laboratorio, las vistas previas y una página con dos instancias. El propietario revisó y aprobó E01 para el octavo commit.

## 2026-12-08 · Catálogo de experimentos de Física RM

- Se publicó el sexto commit `09571e3` y se verificó el identificador de `FISICA_RM` en GitHub.
- Se revisaron 53 intercambios disponibles en ocho chats del proyecto CEREBRO-FÍSICA. Parte de las respuestas largas estaba recortada. El [catálogo](EXPERIMENTOS.md) reúne 27 propuestas basadas en ejemplos o demostraciones explícitas y seis adaptaciones, vinculadas a los capítulos y epígrafes del Word.
- El propietario revisó y aprobó el catálogo, que propone tres niveles de prioridad y una prueba de referencia por actividad. El material privado de consulta queda fuera de Git. No se modificaron Django, SQLite, el Word ni los simuladores.

## 2026-12-08 · Laboratorio virtual y relajación T1 y T2

- Se publicó y verificó `2b96d5f` en la rama `FISICA_RM` de GitHub. El propietario revisó y aprobó el laboratorio y el simulador de relajación T1 y T2 del sexto commit local.
- La migración `0004_experimentos` crea la ficha reutilizable de relajación en borrador y la relación protegida con los bloques. Admin ofrece un selector por nombre. Un registro cerrado de módulos controla las plantillas y los scripts disponibles.
- Se creó el catálogo y el lector individual. El mismo simulador SVG se puede insertar varias veces con controles independientes. Se separó el cálculo físico del dibujo y se limitaron las descargas a las vistas que muestran simulaciones.
- Tras verificar el respaldo local, se activó la ficha en SQLite y se insertó un bloque en orden 95 del capítulo 3, entre T2 y T2*, con aprobación del autor. Se conservaron los 1.053 bloques anteriores y los 16 capítulos siguen en borrador. No se modificó el Word.
- Pasaron 36 pruebas de Django y 4 pruebas de cálculo en Node. Se probaron en Chrome el laboratorio, el capítulo y dos instancias simultáneas a 320, 375 y 1.280 px. Los ajustes no generaron peticiones de red. Se verificaron los porcentajes de referencia y el acceso al laboratorio local sin sesión.

## 2026-12-08 · Vista previa privada y biblioteca pública de Física RM

- Se publicó el cuarto commit `4c1d3c6` en `FISICA_RM` y se verificó el identificador remoto. El propietario revisó y aprobó la vista previa privada y la biblioteca pública del quinto commit local.
- Admin incluye vistas previas de biblioteca y capítulo protegidas por OTP y permisos. Comparten la presentación del sitio público, muestran el estado editorial y omiten analítica y recursos externos. El listado y la lectura permiten regresar a Admin.
- La portada, el lector por slug y los archivos de figuras consultan `Capitulo.objects.publicados()`. El índice por epígrafes y los enlaces anterior, siguiente y biblioteca mantienen al lector en Física RM. Las imágenes se cargan bajo demanda y la hoja de estilos se limita a la sección.
- Pasaron 31 pruebas de Django en memoria. Se comprobaron fechas, retirada de publicaciones, acceso directo a figuras, permisos, saneamiento y navegación. En Chrome se probaron la biblioteca pública con tres capítulos sintéticos y la vista previa de los 15 capítulos importados a 320, 375 y 1.280 px, con 88 imágenes, 32 tablas y 418 fórmulas. Se verificaron enlaces de teclado y desplazamiento de expresiones anchas. No se modificaron los 16 borradores locales ni se aplicaron migraciones.

## 2026-12-08 · Figuras, ecuaciones, tablas y bibliografía en Admin

- Se publicó el tercer commit `7cbabb4` y se verificó su identificador en GitHub en `FISICA_RM`. El propietario revisó y aprobó las mejoras editoriales del cuarto commit local.
- Se aplicó `0003_leyenda_y_bibliografia` exclusivamente en SQLite local tras verificar el respaldo. Se conservaron los valores anteriores de los 16 capítulos y 1.053 bloques. Las figuras admiten PNG o JPEG, vista previa, ampliación privada y pie independiente del texto alternativo.
- Se añadió edición visual básica de símbolos, índices, potencias, raíces y fracciones en ecuaciones independientes, con acceso a MathML. Las tablas tienen título y controles de filas y columnas. El bloque Bibliografía admite listas y enlaces. El autor puede reclasificar textos sin cambiar su UUID.
- Al contrastar con el Word se detectaron 23 expresiones alteradas al convertir el estilo matemático de negrita cursiva de Office. Con autorización del propietario y un segundo respaldo, se omitió ese estilo en la conversión de las expresiones afectadas. Solo se modificó el MathML de 16 bloques de los capítulos 4, 10 y 14 y la fecha de modificación de esos capítulos. El Word, la comparativa y los datos permanecen fuera de Git.
- Pasaron 26 pruebas de Django. Se verificaron los formularios de los 1.053 bloques y la integridad de SQLite. En Chrome, a 375 y 1.280 px, se comprobaron las 15 lecturas importadas, 88 imágenes, 32 tablas y 418 expresiones matemáticas. El MathML del navegador coincide con la conversión revisada. Quedan la revisión científica del autor y la revisión previa al despliegue de CKEditor.

## 2026-12-08 · Edición privada de bloques y CKEditor

- El propietario revisó y aprobó la edición de bloques. El tercer commit local de `FISICA_RM` reúne los modelos, las dos migraciones, la lectura y edición en Admin, las pruebas y la documentación. Los borradores de SQLite y las figuras privadas permanecen fuera de Git.

- En «Leer capítulo» se puede activar «Editar bloques», insertar después de un bloque o al final, cambiar la posición y eliminar con confirmación. Se exige OTP y permiso para la operación. Una transacción protege el orden y se rechazan formularios de versiones anteriores del capítulo.
- CKEditor 4.17.1 se abre para un solo texto, epígrafe o tabla. El servidor valida etiquetas, atributos y enlaces. Los marcadores numerados preservan el MathML integrado. Las ecuaciones independientes usan MathML y los separadores se pueden mover o borrar. Se admite PNG privado y edición del texto alternativo. Al sustituir o retirar una imagen se conserva el archivo anterior.
- Pasaron 21 pruebas en memoria y la comprobación de migraciones. Se verificaron los 1.050 formularios con datos replicados y se procesaron 900 bloques con el conversor de CKEditor en Chrome. Se compararon texto sin espacios, enlaces y cantidades de fórmulas y filas. Se probaron guardados de muestra en escritorio y a 375 px con teclado, incluida la creación de tablas. Las huellas de ambas tablas editoriales locales no cambiaron.
- Quedan pendientes los pies de imagen, el editor visual de ecuaciones, la revisión científica y elegir una versión con soporte de seguridad antes del despliegue. La edición estándar de [CKEditor 4](https://ckeditor.com/ckeditor-4/) terminó su soporte en junio de 2023.

## 2026-12-08 · Importación local del Word y lectura privada

- Se creó la migración `0002_bloquecontenido_and_more`. Cada bloque pertenece a un capítulo mediante una clave externa y tiene una posición única dentro del capítulo.
- Tras respaldar SQLite se importaron 15 borradores con 1.050 bloques. Los epígrafes 1 a 14 se separaron por numeración, incluidos 13 y 14 aunque usaban otro nivel de título. Se conservó 10.2 dentro del 10. La introducción acompaña al primero y el capítulo final agrupa 15 a 34 y la bibliografía bajo un título editorial nuevo.
- Se añadió «Leer capítulo» en Admin. La lectura y las figuras exigen permiso y sesión OTP. Las 88 imágenes PNG se guardaron sin recomprimir en `MediaPrivada/`, excluida de Git. La conversión puntual usó la hoja OMML2MML de Office en el equipo local. El conversor y el contenido no se distribuyen en Git.
- Pasaron 15 pruebas de Django. Se verificaron la integridad y las relaciones de SQLite, el contenido ordenado y la igualdad binaria de las imágenes. Con datos de capítulos replicados en memoria y una cuenta de prueba se verificaron las 15 vistas, 88 figuras, 418 expresiones matemáticas, 32 tablas y 176 enlaces externos. Pendientes la revisión visual completa y la validación científica.

## 2026-12-08 · Fichas de capítulos y Django Admin

- Se publicó el segundo commit (`3a67746`) en GitHub en la rama `FISICA_RM`.
- Se añadió `Capitulo` con UUID permanente, slug único, datos editoriales, orden y fecha de publicación en UTC. El listado permite editar posiciones, buscar y filtrar. Una publicación futura aparece como «Programado».
- Se generó `FISICARM.0001_initial` y se aplicó únicamente a SQLite local tras verificar la copia de seguridad. Se comprobó la integridad y se compararon las tablas anteriores. Django añadió el tipo de contenido, cuatro permisos y el registro de migración, con la correspondiente actualización de contadores.
- Pasaron 14 pruebas en memoria, incluido el acceso al administrador con OTP sintético, la edición sin cambiar el UUID, la detección de slug duplicado, la reordenación y la selección por fecha. Se revisaron las vistas de lista y edición con registros de demostración aislados.
- La portada pública todavía no consulta los capítulos. Los bloques de contenido y CKEditor quedan pendientes. Sin cambios en cuentas locales, Azure ni PostgreSQL.

## 2026-12-08 · Aplicación y navegación de Física RM

- Tras la revisión de la portada se retiró el enlace al índice general del contenido de Física RM. La biblioteca ocupa una sección propia en la portada y muestra un aviso mientras no haya capítulos publicados. Se añadió una prueba que distingue el contenido de la página del menú compartido.

- Se publicó el primer commit de documentación (`24de660`) en la rama `FISICA_RM` de GitHub.
- Se registró `FISICARM.apps.FisicarmConfig` en la configuración común que heredan los entornos local y de pruebas. La portada pública `/fisica-rm/` utiliza la ruta con nombre `fisicarm:inicio` y la plantilla compartida.
- Se añadió la pestaña «Física RM», el indicador de página activa y una ilustración SVG decorativa. En móvil se centra el último enlace si queda solo y se permite dividir «CASOS/PORTAL» por la barra.
- Se añadieron pruebas de acceso anónimo sin consultas a la base de datos y de compatibilidad con una entrada sintética en `/rm/fisica/<id>/`. La prueba histórica verifica el enlace y el contenido sin validar el marcado completo por un cierre de encabezado incorrecto ya existente.
- Pasaron las diez pruebas de Django, incluida la de navegación independiente, y el chequeo del sistema. No se detectaron migraciones pendientes. Chrome verificó cuatro páginas a 320, 390, 768 y 1440 px sin desbordamiento horizontal, con navegación por teclado desde Inicio a Física RM. Se bloquearon las llamadas externas en la prueba de navegador.
- Sin cambios en los modelos de datos, dependencias ni despliegue. Persiste el aviso anterior de Dash sobre `pkg_resources`.

## 2026-12-08 · Preparación local de Física RM

### Trabajo realizado

- Se comprobó que la rama local `main` estaba limpia y coincidía con GitHub en `c269782` («Funcionamiento del buscador»).
- Se creó y activó la rama local `FISICA_RM` desde esa versión.
- Se prepararon el plan de desarrollo y este registro en la raíz de `webpage/`.
- Se adaptaron las instrucciones locales en [AGENTS.md](AGENTS.md) y se conservó el archivo original de la carpeta superior.
- Se revisaron los tres documentos con el propietario y se reunieron en el primer commit local de documentación de la rama.

### Decisiones recogidas en el plan

- Priorizar CKEditor para editar textos desde Django Admin y revisar su seguridad antes de integrarlo.
- Permitir que el administrador seleccione un experimento por nombre y lo coloque entre bloques de texto. Reutilizar el mismo simulador en el laboratorio.
- Documentar el código en español y agrupar pasos relacionados en una sola autorización, con explicaciones breves y revisión al final del bloque.

### Alcance

Esta entrega solo prepara la rama y la documentación. No incorpora código de aplicación, migraciones, cambios científicos ni contenido multimedia. No requiere operaciones sobre bases de datos ni despliegue.
