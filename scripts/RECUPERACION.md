# RadiologyModels · Operación y recuperación

**Situación a 9 de diciembre de 2026.** Sigue activa la instalación original. El conmutador todavía no está instalado. No ejecutar las órdenes de cambio en la VM actual. La fusión en GitHub no requiere reiniciar servicios.

## Si hoy falla la web

1. Anotar la hora UTC, el síntoma y las rutas afectadas. Comprobar la portada, un artículo con imagen y el buscador. En la VM consultar `systemctl is-active nginx gunicorn`, `sudo nginx -t` y los registros recientes de ambos servicios. Mantener los registros en privado.
2. Si el fallo afecta al servicio actual, diagnosticar primero el proceso, el disco y la conexión a PostgreSQL de Azure. El servicio PostgreSQL local puede estar inactivo. No sustituir el código por la etiqueta v1 ni restaurar datos por un fallo de red.
3. Ante indicios de corrupción, detener las escrituras y las tareas programadas que escriben, conservar evidencias y coordinar la recuperación de datos descrita abajo.

## Protección local de la configuración · 8.1 y 8.2

Se ha elegido conservar la instalación original y preparar la reconstrucción sin contratar otra VM, una instantánea ni un servidor de pruebas. La copia es puntual. Mantener el ZIP de la web, la configuración cifrada, el lector y la frase de recuperación en ubicaciones privadas. Guardar la frase en un gestor de contraseñas separado del archivo. Si se pierde la frase no hay restablecimiento.

### Desde PowerShell de Windows

Desde la carpeta `webpage`, sustituir el destino por el usuario y el servidor conocidos. Comprobar la identidad del servidor por un canal independiente si SSH avisa de un cambio de huella. No desactivar la comprobación.

```powershell
$destino = 'usuario@servidor'
Get-Content -Raw -Encoding utf8 .\scripts\auditar_vm.py | ssh -o StrictHostKeyChecking=yes $destino 'cd ~/webpage && appprojectenv/bin/python -B -'
$python = 'C:\Program Files\Microsoft SDKs\Azure\CLI2\python.exe'
& $python -I -B .\scripts\copiar_configuracion.py --copiar $destino
```

El primer comando SSH produce el inventario general. Para la descarga, elegir una frase exclusiva de al menos 16 caracteres y repetirla. Después, SSH puede pedir la contraseña del servidor. No poner ninguna en la línea de comandos. El script remoto se ejecuta en memoria y solo se envía por la conexión autenticada. Nunca ejecutar el inventario privado directamente ni redirigirlo a un archivo.

El resultado queda junto a `webpage` en una carpeta nueva `Configuracion-VM-AAAAMMDD-HHMMSS`. Contiene `configuracion.rmenc`, `SHA256.txt` y `verificacion.json`. El archivo utiliza scrypt con sal aleatoria, AES-256-GCM y cabecera autenticada. Se vuelve a leer tras escribirlo. Conservar también una copia de `copiar_configuracion.py` para poder abrirlo en un equipo con Python 3.11 o posterior y cryptography. No hace falta iniciar sesión en Azure para utilizar el lector.

### Verificar sin extraer secretos

Elegir la carpeta de la ejecución que se desea revisar y escribir su nombre real. Reabrir la copia con la frase guardada para comprobar que se puede recuperar.

```powershell
$copia = '..\Configuracion-VM-AAAAMMDD-HHMMSS\configuracion.rmenc'
& $python -I -B .\scripts\copiar_configuracion.py --verificar $copia
```

- Revisar que `faltan` esté vacío y `omisiones` sea cero. Los datos se conservan cifrados incluso si faltó una parte. Si falta la salida de `sudo -n nginx -T`, revisar en la sesión SSH con `sudo nginx -t` y comprobar los includes localmente. No pegar las configuraciones en el chat.
- Comprobar que nginx.service y gunicorn.service estén activos y que portada, js y css respondan con 200. Un código distinto requiere investigar Nginx, el certificado y el dominio canónico. Un socket inactivo puede corresponder a un servicio iniciado directamente.
- Revisar las dos tareas en la sesión privada. Los contadores son indicios. Comprobar sus scripts, ficheros auxiliares y credenciales externas. No reiniciar cron en una réplica.
- Comparar las versiones de Python, pip y paquetes. El inventario no contiene los paquetes instalables. Confirmar que se pueden obtener antes de considerar reproducible el entorno.
- `pg_dump` indica la versión principal disponible. La descarga no lee el contenido de PostgreSQL. Un cliente 12 no sirve para volcar un servidor 18. El procedimiento siguiente utiliza el cliente 18.6 de Docker Desktop.

### Solo para una recuperación real

En un volumen privado cifrado, elegir un archivo ZIP nuevo y emplear `--recuperar` con `--salida`. El archivo resultante contiene secretos en claro. No abrirlo en una carpeta sincronizada ni subirlo al repositorio.

```powershell
& $python -I -B .\scripts\copiar_configuracion.py --recuperar $copia --salida 'X:\Privado\configuracion-recuperada.zip'
```

Revisar el inventario y los permisos antes de reconstruir. Las salidas de `systemctl cat` incluyen comentarios con la ubicación de cada unidad y sus modificaciones. Separar cada archivo y sus ajustes al reconstruir. Restaurar los sitios y enlaces de Nginx usando el inventario, sin copiar el volcado de `nginx -T` sobre nginx.conf. Recuperar cada .env en su ruta y limitar su lectura al servicio. Reemitir certificados y recuperar las claves externas por su procedimiento propio. Validar primero en un entorno aislado con los envíos y tareas deshabilitados.

Esta selección excluye las claves TLS, las llaves SSH, el cron de otros usuarios, los datos de PostgreSQL y el sistema completo. Revisar cualquier archivo que Nginx, Gunicorn o las tareas referencien fuera de los directorios cubiertos. Una copia íntegra de los archivos seleccionados no demuestra que la reconstrucción completa funcione.

## Copia lógica de PostgreSQL · 8.2.1 a 8.2.3

Desde Windows, abrir Docker Desktop en modo Linux. Usar la versión instalada de Python de Azure CLI, el entorno local de Django y la imagen local `postgres:18.6-bookworm`. Sustituir el usuario, el servidor y las fechas. No escribir contraseñas en los comandos ni compartir el contenido de la base.

```powershell
$python = 'C:\Program Files\Microsoft SDKs\Azure\CLI2\python.exe'
$copia = '..\Configuracion-VM-AAAAMMDD-HHMMSS\configuracion.rmenc'
& $python -I -B .\scripts\copiar_postgresql.py --copiar usuario@servidor --config $copia
```

1. **8.2.1.** Introducir la frase de la configuración. El lector comprueba la autenticidad, contrasta los destinos de los dos archivos .env y toma las credenciales de la ruta usada por WSGI. Si el servicio usa variables externas o se cambió la configuración tras la copia, revisar antes el origen. Para un nombre privado de siete etiquetas, el script comprueba el registro A exacto en la zona DNS vinculada al único servidor PostgreSQL 18 activo de la suscripción. Se requiere acceso de lectura al servidor y a la zona. La VM debe resolver el nombre privado y el oficial a la misma dirección del inventario. El túnel SSH y la validación del certificado TLS utilizan el nombre oficial. SSH solicita la contraseña de la VM y abre un puerto temporal en 127.0.0.1. Antes de iniciar pg_dump comprueba por SSH que el archivo de WSGI de la VM, leído con dotenv, corresponda al servidor, base y usuario previstos. Esta comprobación no inspecciona el entorno en memoria del proceso Gunicorn. Si hay discrepancias se detiene sin enviar la contraseña de PostgreSQL. Se verifica la clave SSH conocida y el certificado TLS de Azure.
2. **8.2.2.** pg_dump 18.6 lee una sola base con transacciones de solo lectura y limita a diez segundos la espera de bloqueos iniciales. Puede consumir recursos de la base y tráfico de salida. Evitar la coincidencia con cambios de esquema. Windows cifra el flujo en AES-256-GCM antes de guardarlo. Se reutiliza la frase con sal y clave derivada nuevas. El archivo definitivo `base.rmenc` solo se publica tras finalizar pg_dump y autenticar el contenido. Un archivo parcial no es una copia válida. Conservar también el lector, el SHA-256 y la frase en un gestor separado.
3. **8.2.3.** El túnel se cierra antes de la restauración. El contenedor nuevo utiliza un directorio temporal de hasta 6 GiB sin acceso a la red. pg_restore se detiene ante un error. Se comprueban las tablas del esquema public, las migraciones y los tipos de contenido de Django. Solo se guardan recuentos en `verificacion.json`. La prueba no acredita la correspondencia con los medios, los roles globales de Azure ni las funciones completas de Django. No se modifica la base original.

Si la descarga ya se autenticó y falla la restauración, conservar el archivo y repetir solo la prueba local sin conexión a la VM.

```powershell
& $python -I -B .\scripts\copiar_postgresql.py --ensayar '..\PostgreSQL-VM-AAAAMMDD-HHMMSS\base.rmenc'
```

La prueba omite la asignación de propietarios y permisos originales. En una recuperación real hay que reconstruir roles, permisos, extensiones y parámetros del servidor por separado y contrastar el momento del volcado con Media. El programa solo admite como destino de restauración una base de ensayo desechable. Para un incidente real, preparar una restauración supervisada a un destino distinto de la base activa.

## Preparación local del candidato

Desde `webpage`, ejecutar en PowerShell con Python 3.11 o posterior y el paquete de diseño v1 original en la carpeta superior.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.preparar_version
```

La carpeta nueva bajo `.local/candidato854-*` contiene `codigo.zip` y `SHA256.txt`. Se parte del commit 32 `9deafd0`, que incorpora la adaptación del buscador a googletrans. Se superponen el diseño v1 verificado, `Webb/settings_produccion.py` y el campo histórico que necesitan las migraciones. El ZIP de la etiqueta v2 anterior no incorpora estos cambios. Mantener el paquete privado y verificar la huella tras la transferencia. La instalación del código pertenece a 8.6.

Para repetir la prueba del paquete desde PowerShell, sustituir el sufijo por el de la carpeta creada. Docker usa la imagen de 8.5.3 y datos inventados, sin red.

```powershell
$lote = (Resolve-Path .\.local\candidato854-SUFIJO).Path
docker run --rm --network none --read-only --tmpfs /tmp:rw,mode=1777,size=768m -v "${lote}:/lote:ro" -v "${PWD}/scripts/produccion:/pruebas:ro" --entrypoint python radiologymodels-ensayo:produccion853 -B /pruebas/probar_candidata.py
```

## Preparación privada de la VM · 8.5.4

Con Azure CLI en la suscripción correcta y la huella SSH previamente comprobada, el propietario puede preparar la configuración desde PowerShell. El comando requiere los directorios e intérprete creados en 8.5.2 y 8.5.3.

```powershell
& 'C:\Program Files\Microsoft SDKs\Azure\CLI2\python.exe' -I -B .\scripts\preparar_servicio_vm.py usuario@servidor
```

El lanzador comprueba la zona DNS privada de Azure. El programa remoto confirma el alias de WSGI, el registro A y el nombre oficial del certificado. Lee el archivo de la web anterior únicamente dentro de la VM. Guarda el nombre, usuario, contraseña y servidor oficial de PostgreSQL junto a una clave de sesión nueva en `~/webpage_nueva/privado/conexion.json`. Mantiene la clave generada en ejecuciones sucesivas. Si los datos cambian, se detiene sin sobrescribirlos. Nunca publicar ese archivo, mostrarlo en pantalla ni enviarlo al repositorio.

| Ruta bajo webpage_nueva | Uso durante la preparación |
|---|---|
| `privado/conexion.json` | Archivo privado 0600 dentro de un directorio 0700. |
| `preparacion/gunicorn-rm.service` | Unidad renderizada para revisión. No se copia a /etc ni se habilita. |
| `entorno-tls.conf` | Almacén de certificados del sistema para el nuevo intérprete. |
| `codigo/MediaPrivada` | Borradores de RM. |
| `codigo/.local/transferencias` y `codigo/.local/respaldos-articulos` | Paquetes y respaldos editoriales privados. |
| `publico/static` | Destino de collectstatic, inicialmente restringido. |

La carpeta pública de medios sigue siendo la de la instalación original. El perfil de la candidata mantiene el correo desactivado, cookies separadas y conexiones verificadas con TLS y transacciones de solo lectura por defecto. Esta última opción previene escrituras accidentales, pero no sustituye los permisos del servidor. No utilizar esta configuración para migrar. Para comprobar escrituras, sesiones de administrador y OTP se necesita una base aislada. El servicio está restringido a lectura del sistema de archivos salvo su directorio de ejecución y temporales privados.

La comprobación manual por SSH se limita a `systemd-analyze --man=no verify ~/webpage_nueva/preparacion/gunicorn-rm.service`, `stat -c '%a %n' ~/webpage_nueva/privado{,/conexion.json}` y `systemctl is-active nginx gunicorn`. El comando de validación examina la unidad sin arrancarla.

## Ensayo privado y retorno · 8.6

El lanzador requiere el ZIP privado original de 8.5.4 bajo `.local/candidato854-*/codigo.zip`. Conservarlo junto a su huella fuera de Git. Regenerarlo puede cambiar los metadatos de compresión. Una huella distinta requiere una nueva revisión. El supervisor comprueba el SHA-256 antes de extraer y vuelve a cotejar los archivos instalados. Si detecta un cambio, se detiene y conserva el destino.

Desde PowerShell en `webpage`, con la clave del servidor SSH ya verificada, sustituir el destino por el usuario y el servidor propios.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.ensayar_vm usuario@servidor
```

1. Solo se instala bajo `~/webpage_nueva`. La carpeta `codigo/static` es fuente de recursos y `publico/static` contiene la recopilación. Se mantienen los permisos privados del directorio superior. El Nginx de ensayo corre como el propietario. Falta preparar el acceso mínimo del Nginx público a los recursos antes de la activación.
2. El proceso de Django usa una configuración temporal con SQLite, una imagen inventada y un capítulo de demostración. Prueba el rechazo sin OTP, inicia sesión con un segundo factor temporal, guarda un bloque mediante Django Admin y elimina la cuenta sintética. Se deshabilitan el correo y las conexiones salientes de Django. Los formularios del navegador quedan bloqueados.
3. Un Nginx independiente usa sockets Unix en directorios privados. La prueba HTTPS valida un certificado temporal de localhost. Para consultar la versión anterior, el proxy solo admite la portada, el JS y el CSS del diseño, con validación del certificado real por loopback. Se alternan las configuraciones privadas y se detiene y vuelve a arrancar el Gunicorn de ensayo. El Nginx y el Gunicorn originales deben seguir activos y conservar sus PID.
4. Esperar a «Vista privada verificada». Abrir [Física RM](http://127.0.0.1:8765/fisica-rm/), entrar en el laboratorio y mover el control de tiempo de Relajación. El navegador usa HTTP de bucle local sobre SSH. No introducir contraseñas. Para repetir la comprobación de Chrome en otra terminal desde `webpage`, ejecutar `node scripts/verificar_previa.cjs` con las herramientas locales de 7.4.
5. Pulsar Intro en la consola del lanzador. A los 30 minutos de la apertura también finaliza el supervisor. Esperar «Ensayo cerrado. Retorno verificado.» y comprobar que el puerto local se ha cerrado. Se conservan el código y los estáticos. Los procesos de ensayo, el certificado y SQLite son temporales. Si hay una interrupción anómala, revisar el socket y los procesos antes de repetir. No borrar archivos de la instalación anterior ni reiniciar sus servicios.

### Repetición aislada en Docker

Usar la imagen de 8.5.3, el ZIP revisado y un certificado local desechable fuera de Git. Ejecutar en PowerShell desde `webpage`. La respuesta de la versión anterior se simula dentro del contenedor. El resto del recorrido privado usa Nginx, Gunicorn y Django reales.

```powershell
docker build --network none -t radiologymodels-ensayo:previa86 -f scripts/produccion/Dockerfile.previa scripts/produccion
$lote = (Get-ChildItem .local -Filter 'candidato854-*' -Directory | Where-Object { (Get-FileHash (Join-Path $_.FullName 'codigo.zip')).Hash -eq '033ad8b4f3ab73d77e92085c84b17422fc57d11184c2fcadc7f359ff401ff5dc' } | Select-Object -First 1).FullName
$cert = (New-Item -ItemType Directory -Path ".local/cert86-$([guid]::NewGuid())").FullName
& 'C:\Program Files\Git\usr\bin\openssl.exe' req -x509 -newkey rsa:2048 -nodes -days 1 -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost' -keyout "$cert/key.pem" -out "$cert/cert.pem"
docker run --rm --network none --read-only --tmpfs /tmp:rw,mode=1777,size=768m -v "${cert}:/cert:ro" -v "${lote}:/lote:ro" -v "${PWD}/scripts/produccion:/pruebas:ro" --entrypoint python radiologymodels-ensayo:previa86 -B /pruebas/probar_previa.py
```

El ensayo no activa la unidad de systemd ni prueba la conmutación pública. Las condiciones siguientes continúan vigentes.

## Restauración, migraciones y transferencia en local · 8.7.1–8.7.3

Ejecutar desde `webpage` con Docker Desktop en modo Linux. Se requieren las imágenes locales de 8.5.3 y PostgreSQL 18.6, el ZIP revisado de 8.5.4 y la biblioteca local de borradores. La imagen se construye solo con los binarios. No colocar bases, paquetes ni secretos en el directorio de construcción.

```powershell
docker build --network none -t radiologymodels-ensayo:migraciones87 -f scripts/produccion/Dockerfile.migraciones scripts/produccion
$python = 'C:\Program Files\Microsoft SDKs\Azure\CLI2\python.exe'
& $python -I -B .\scripts\ensayar_migraciones.py --sintetica
```

La opción sintética crea y restaura un volcado de prueba. En ambos modos se usa la biblioteca de Física RM de SQLite en memoria. Una vez comprobado el recorrido, indicar las dos copias locales y conservar el archivo SHA256.txt correspondiente junto a cada una.

```powershell
& $python -I -B .\scripts\ensayar_migraciones.py --copia ..\PostgreSQL-VM-20261209-180238\base.rmenc --medios ..\Copia-VM-2026-12-09\webpage.zip
```

Introducir la frase únicamente en el terminal. El lector comprueba la huella y autentica el volcado en memoria. PostgreSQL escucha por socket Unix en un contenedor sin red. El almacenamiento temporal se descarta al terminar. El informe local de contadores e identificadores técnicos de la última ejecución con copia queda en `.local/resultado_87.json`. Si falla antes de escribir el informe, comprobar la fecha del fichero antes de atribuirlo a la última ejecución.

1. **Restauración.** Verificar los recuentos de 8.2. La restauración omite propietarios y permisos de Azure. El rol local tiene privilegios elevados dentro de la base temporal.
2. **Migraciones.** Cotejar el conjunto exacto de migraciones pendientes del paquete aprobado y exigir cero pendientes tras aplicarlas. La comparación SHA-256 usa las columnas originales y respeta filas duplicadas. Solo se admiten altas adicionales en el historial, los tipos de contenido y los permisos. Los valores nuevos de procedencia editorial deben identificar el contenido histórico.
3. **Aplicaciones.** Consultar los modelos y probar diez rutas mediante el cliente de Django. Los índices de fallo siguen el orden de `aplicaciones()`, desde cero. El inventario compara rutas de campos de archivo con los nombres del ZIP de la VM y distingue valores predeterminados sin fichero. No comprueba enlaces incrustados en HTML ni la reproducción de cada archivo.
4. **Transferencia.** Verificar conflictos, respaldo temporal, repetición sin cambios, reexportación, lectura con OTP y bloqueo anónimo. Se comparan las filas de las tablas ajenas antes y después. Se deshacen las escrituras temporales del acceso de prueba. El contenido debe permanecer en borrador.

Exigir `paso = completo` y revisar aparte las ausencias de medios y el historial de migraciones ajenas al grafo vigente. Las comprobaciones se refieren a estas copias concretas. Conservar los originales y revisar cualquier discrepancia antes de plantear cambios en producción.

## Retorno después de migrar · 8.7.4

**Mantener cerrada la edición durante el retorno.** En el paquete inicial, la aplicación antigua desconoce la columna obligatoria `editor_origen`. Un alta de prueba produjo el error 23502. Cambiar solo el proxy no restablece la compatibilidad de las escrituras. No ejecutar migraciones inversas para intentar solventarlo. Podrían eliminar datos nuevos.

### Repetir el ensayo

Desde PowerShell en `webpage`, con las imágenes previas de Python 3.8, Nginx y migraciones disponibles en Docker Desktop. La opción sintética utiliza código y dos recursos públicos de la copia histórica, los borradores locales y una base antigua simulada. La segunda orden de ensayo solicita la frase en la consola y restaura la base real en memoria. Nunca usar credenciales reales como argumentos.

```powershell
docker build --network none -t radiologymodels-ensayo:retorno874 -f scripts/produccion/Dockerfile.retorno scripts/produccion
$python = 'C:\Program Files\Microsoft SDKs\Azure\CLI2\python.exe'
& $python -I -B .\scripts\ensayar_migraciones.py --retorno --sintetica --medios ..\Copia-VM-2026-12-09\webpage.zip
& $python -I -B .\scripts\ensayar_migraciones.py --retorno --copia ..\PostgreSQL-VM-20261209-180238\base.rmenc --medios ..\Copia-VM-2026-12-09\webpage.zip
```

El informe de la copia está en `.local/resultado_874.json`. Verificar `paso`, `https`, `filas_intactas` y los resultados de `anterior`. Un ensayo completo con `alta=false` confirma la limitación. La opción `alta_default` se refiere únicamente a una única tabla de la réplica y a una transacción revertida. Ninguna prueba altera el esquema de Azure. El cotejo final de filas excluye el estado de las secuencias de la réplica, que PostgreSQL puede avanzar incluso si se deshace el alta.

Para consultar las operaciones de Dash y los permisos desde la VM se puede repetir este diagnóstico por SSH, sustituyendo el destino. Solo devuelve el resumen técnico y las directivas de sitio seleccionadas. No compartir certificados ni archivos de configuración completos.

```powershell
Get-Content -Raw -Encoding utf8 .\scripts\produccion\auditar_retorno.py | ssh -T -o StrictHostKeyChecking=yes usuario@servidor 'cd ~/webpage && appprojectenv/bin/python -B -'
```

### Configuraciones de transición

Generar ambos sitios de transición en un directorio local nuevo, sustituyendo usuario_de_la_vm por el propietario real de la web. El generador se detiene si ya existe y resuelve la ruta de administración mediante Django. No instala nada.

```powershell
.\.venv\Scripts\python.exe -B scripts/produccion/sitios.py .local/sitios874-revision --usuario usuario_de_la_vm
```

- El sitio anterior usa `/run/gunicorn.sock` y los estáticos históricos. La candidata usa `/run/gunicorn-rm/web.sock` y una copia pública separada en `/var/www/radiologymodels-rm/static`. Ambos conservan la ruta existente de Media. No abrir el directorio privado de la candidata. Antes de activar, copiar únicamente los estáticos recopilados y verificar sus huellas, la lectura por el usuario de Nginx y el acceso al socket.
- Se conserva el dominio canónico, la redirección de www y las rutas de Certbot. El ensayo usa certificados desechables. Verificar `nginx -t` con los certificados, inclusiones y permisos efectivos en la VM antes de cualquier recarga. Comprobar la renovación de certificados. No se activó HSTS.
- Durante la transición se permiten GET y HEAD, se bloquea el panel y se eliminan cookies y autorización antes de llegar al proxy. Esto también deshabilita temporalmente los formularios. Asegurar la lectura en la conexión de **ambos** servicios y controlar las tareas programadas por separado. El rol actual tiene permisos de escritura. Nginx no puede impedir una escritura interna.
- Si es necesario volver, mantener la edición cerrada y usar la configuración anterior solo tras verificar el contrato de conmutación descrito abajo. Confirmar la versión de la portada y los estáticos, revisar errores y conservar todos los datos nuevos. Si falla la lectura, mantener la página en mantenimiento. No reabrir el editor antiguo sobre contenido Tiptap sin validar su conservación.
- El perfil separado `operacion/nueva.conf` admite sesiones y formularios. Para reabrir escrituras habrá que aprobar su activación y ajustar Django y Gunicorn. Revisar la compatibilidad de las altas históricas, los permisos de escritura de la unidad, las integraciones y las copias recientes. Las configuraciones de transición por sí solas no habilitan la edición.

## Compatibilidad de altas y permisos · 8.7.4.1 y 8.7.4.2

El ZIP instalado en 8.6 sigue intacto. El fallo 23502 del ensayo inicial se reproduce cuando se usa ese ZIP sin la ampliación. El ensayo siguiente superpone exclusivamente las ocho migraciones de compatibilidad y su auxiliar al código desechable. Para preparar una versión desplegable hay que incorporar además `Webb/settings_archivos.py`, revisar la nueva huella y cotejar el lote antes de instalarlo. No basta con publicar la rama en GitHub.

### Altas y Dash

Reutilizar la imagen de 8.7.4. Desde PowerShell en `webpage`, ejecutar primero el caso sintético. Para el segundo, introducir la frase únicamente en el terminal. No usar la conexión de producción.

```powershell
$python = 'C:\Program Files\Microsoft SDKs\Azure\CLI2\python.exe'
& $python -I -B .\scripts\ensayar_migraciones.py --compatibilidad --retorno --sintetica --medios ..\Copia-VM-2026-12-09\webpage.zip
& $python -I -B .\scripts\ensayar_migraciones.py --compatibilidad --retorno --copia ..\PostgreSQL-VM-20261209-180238\base.rmenc --medios ..\Copia-VM-2026-12-09\webpage.zip
```

En `.local/resultado_8742.json` comprobar las 28 migraciones, ocho reversiones y reaplicaciones, 40 altas de cada versión, ninguna columna de origen sin valor predeterminado, escrituras de Dash en ambos intérpretes, filas intactas y paso completo. La prueba revierte las escrituras sintéticas. La secuencia de identificadores puede avanzar dentro de la réplica. El indicador `retorno_solo_lectura=false` se refiere al impedimento de INSERT. Mantener el retorno público en lectura hasta comprobar también la edición del contenido Tiptap desde el entorno antiguo.

Las ocho migraciones solo cambian la definición de las columnas en PostgreSQL. Cuando falta el valor, PostgreSQL usa `historico`. Un valor explícito como `tiptap` se mantiene. Un NULL explícito sigue prohibido. Cada aplicación se migra en una transacción propia. Se solicita bloqueo exclusivo con espera máxima de cinco segundos por bloqueo. Si se agota, revisar el estado de cada aplicación antes de reintentar. No eliminar la columna ni cambiar filas para recuperar la versión anterior. Deshacer el valor predeterminado restablece el problema original de las altas antiguas.

### Permisos de los servicios

Desde `webpage` en PowerShell, generar los archivos privados en un directorio nuevo según las instrucciones de 8.7.4. `operacion/archivos.conf` es un complemento de systemd para el futuro servicio gunicorn-rm. Comprobar el nombre de usuario y los directorios. La unidad base mantiene la escritura del socket. El complemento añade solo Media, MediaPrivada y respaldos de artículos. Mantiene el código y los archivos de configuración en lectura y no abre la edición en PostgreSQL. Las transferencias administrativas por línea de comandos se realizan por separado.

| Recurso | Acceso previsto |
|---|---|
| /run/gunicorn-rm | Propietario de la aplicación y grupo www-data, directorio 0750, socket 0770. |
| /var/www/radiologymodels-rm/static | Copia pública propiedad de root y grupo www-data, carpetas 0750 y ficheros 0640. No exponer el árbol de trabajo. |
| Media | Propietario de la aplicación, grupo www-data, raíz 2750 y nuevos archivos 0640. Garantizar recorrido por las carpetas superiores. |
| MediaPrivada, respaldos y secretos | Directorios privados 0700, archivos 0600. Nginx carece de acceso. |

La VM tenía Media con el grupo del propietario. Antes de abrir altas, comprobar la herencia de grupo en las carpetas existentes, el acceso a medios antiguos y la creación de ficheros temporales y definitivos. No cambiar propietarios ni permisos recursivamente sin inventariarlos y preparar su restauración. Evitar conceder escritura a www-data. Comprobar los procesos efectivos y el confinamiento de systemd en la VM. Las pruebas siguientes usan distintos UID reales en Docker, sin un systemd activo.

```powershell
$lote = (Get-ChildItem .local -Filter 'candidato854-*' -Directory | Where-Object { (Get-FileHash (Join-Path $_.FullName 'codigo.zip')).Hash -eq '033ad8b4f3ab73d77e92085c84b17422fc57d11184c2fcadc7f359ff401ff5dc' } | Select-Object -First 1).FullName
docker run --rm --network none --read-only --user 0:0 --tmpfs /tmp:rw,mode=1777 --tmpfs /home --tmpfs /var/www --tmpfs /run -v "${lote}:/lote:ro" -v "${PWD}/scripts/produccion:/pruebas:ro" -v "${PWD}/scripts/ensayar_vm.py:/pruebas_host/ensayar_vm.py:ro" -v "${PWD}/Webb/settings_archivos.py:/perfil.py:ro" -e PYTHONPATH=/pruebas_host --entrypoint python radiologymodels-ensayo:retorno874 -B /pruebas/probar_permisos.py
```

El ensayo crea únicamente en almacenamiento temporal sus usuarios de proceso, archivos y certificados ficticios. El directorio de trabajo se monta en partes de solo lectura. Se compara cada estático con la copia compartida, se comprueba la denegación de acceso a recursos privados y se llega por HTTPS al formulario de acceso de Django. En la VM quedan pendientes la validación del complemento con la unidad efectiva, nginx -t y las pruebas con las rutas y el certificado reales.

## Preparación de la ventana · 8.7.5

### Paquete y comprobación privada

Desde PowerShell en `webpage`, asignar a `$usuario` el usuario Linux y a `$vm` el destino SSH conocido en formato usuario@servidor. Mantener el ZIP revisado de 8.5.4 y la carpeta de 8.6. Ejecutar solo la orden que corresponda.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.preparar_mantenimiento --local $usuario
.\.venv\Scripts\python.exe -B -m scripts.preparar_mantenimiento --preparar $vm
```

El paquete de `.local/candidato875-6f09ee4` conserva los 1.572 archivos del ensayo y añade ocho migraciones, su función común y el perfil de archivos del commit 38. SHA-256 de `codigo.zip` para esa revisión y ese paquete de partida, `db17282af1b36bde8100663104efc067a105725f034cd8722cdeae1e2b4bdf11`. Las plantillas se adaptan al usuario y tienen huellas individuales en `manifiesto.json`. Mantener todo el lote fuera de Git.

La preparación usa el entorno paralelo. Coteja la base de 8.6, ensaya las migraciones, OTP y Tiptap en SQLite temporal, compara los 1.442 estáticos y deja dos árboles privados bajo `~/webpage_nueva`, `codigo-6f09ee4` y `preparacion/6f09ee4`. Si encuentra diferencias, conservarlas y revisarlas. La prueba de Nginx usa TLS y sockets temporales. La comprobación de systemd analiza la unidad sola y combinada con el complemento. Ninguna instala servicios. El sondeo como www-data solo lee permisos y recuentos.

Para repetir la prueba de instalación en Docker, asignar a `$base` la ruta absoluta de la carpeta que contiene el ZIP de 8.5.4.

```powershell
docker run --rm --network none --read-only --tmpfs /tmp:rw,mode=1777,size=1g -v "${base}:/base:ro" -v "${PWD}/.local/candidato875-6f09ee4:/lote:ro" -v "${PWD}/scripts/produccion:/pruebas:ro" --entrypoint python radiologymodels-ensayo:retorno874 -B /pruebas/probar_mantenimiento.py
```

### Renovar las copias

Asignar a `$zip` la ruta del ZIP anterior de la web. Usar una consola interactiva y guardar la frase en el gestor de contraseñas.

```powershell
& 'C:\Program Files\Microsoft SDKs\Azure\CLI2\python.exe' -I -B .\scripts\renovar_copias.py $vm $zip
```

La carpeta nueva `../Mantenimiento-VM-AAAAMMDD-HHMMSS` debe contener `resumen.json` y tres subcarpetas, cada una con su informe y SHA-256. La configuración y PostgreSQL se cifran y se verifica la restauración local de la base. El ZIP de la web queda sin cifrar. Restringir el acceso al equipo y al disco. Solo se reutiliza el ZIP si el inventario SHA-256 completo coincide con la VM y se verifica de nuevo la copia. Las lecturas son sucesivas. Si faltan informes o hubo escrituras, repetir con la edición cerrada.

### Secuencia de decisión para 8.8

1. **Antes de tocar el sitio.** Obtener autorización de activación, comprobar tiempo disponible para volver, registrar la hora UTC, la configuración y el destino del enlace original. Comprobar el acceso SSH, el certificado y las respuestas actuales. Si falta tiempo, conservar la web original y renovar la ventana.
2. **Cerrar escrituras.** Coordinar a los editores, revisar las dos tareas programadas y pausar las que escriban. Drenar operaciones en curso. Aplicar las restricciones de transición y verificar que no hay escrituras por otras vías. El filtro HTTP por sí solo no garantiza el bloqueo. Renovar las copias bajo esa protección si no se puede acreditar que siguen vigentes. Contrastar las tres huellas y el informe de restauración.
3. **Preparar permisos y servicios.** Seguir la tabla de 8.7.4.2. Revisar grupo y herencia de Media, conservar los permisos previos y comprobar acceso a imágenes existentes y nuevas. Evitar cambios recursivos indiscriminados. Publicar solo los estáticos cotejados. Instalar los controles revisados como root según el contrato inferior. Verificar la unidad efectiva, el socket, la lectura por www-data y el aislamiento de borradores. Probar Nginx con las rutas y certificados reales antes de recargar.
4. **Datos.** Contrastar el plan con las 28 migraciones ensayadas, incluida la excepción histórica de Dash. Cualquier diferencia obliga a parar. La ejecución en producción requiere un paso autorizado por separado y un contexto de escritura controlado. Mantener los trabajadores de la web en lectura. Verificar las 40 columnas, los registros históricos y las referencias. Simular la transferencia antes de importar como borradores y cotejar después los 16 capítulos, 89 figuras y 34 fichas. Si falla una migración, revisar el estado real antes de reintentar.
5. **Cambio en lectura.** Verificar primero la anterior y probar la nueva por su socket. Solo entonces seguir las órdenes de conmutación de abajo. Comprobar portada, buscador, artículos, imágenes, laboratorio, cabeceras, huellas y registros. Los borradores deben seguir ocultos. Ante errores de lectura, 5xx o recursos de otra versión, volver a la anterior manteniendo la edición cerrada. Si hay exposición de información privada, aislar primero el acceso. Si el retorno falla, mantener el sitio en mantenimiento y preservar los datos.
6. **Reapertura independiente.** Los dos perfiles Django incluyen `default_transaction_read_only=on`. El complemento de archivos por sí solo no permite guardar en PostgreSQL. Antes de abrir, preparar y ensayar un perfil de escritura autorizado, revisar correo y tareas, comprobar OTP, altas, imágenes y respaldos y verificar el sitio de operación. Reanudar una sola instancia de cada tarea. Si hubo escrituras nuevas, conservarlas y reconciliarlas antes de cualquier restauración. Evitar editar contenido Tiptap con el editor antiguo.

## Gunicorn privado y estáticos · 8.8.1

El sitio original sigue atendiendo las peticiones. El servicio adicional usa un trabajador y un socket Unix. Su configuración de Django sigue en lectura. Nginx no apunta a este socket y el servicio carece de habilitación al arrancar. No se aplica el complemento de escritura.

### Repetir las pruebas locales

Desde PowerShell en `webpage`, usar el mismo usuario de Linux con el que se preparó el lote. La primera orden solo reconstruye el inventario en Docker. La segunda prueba los permisos, un fallo controlado y el socket con servicios reales dentro del contenedor. Las llamadas a systemd del ensayo se simulan.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.instalar_gunicorn_vm --local $usuario
$lote=(Resolve-Path .local/candidato875-6f09ee4).Path
docker run --rm --network none --read-only --user 0:0 --tmpfs /tmp:rw,mode=1777 --tmpfs /home --tmpfs /var/www --tmpfs /run -v "${lote}:/lote:ro" -v "${PWD}/scripts/produccion:/pruebas:ro" -v "${PWD}/scripts/ensayar_vm.py:/pruebas_host/ensayar_vm.py:ro" -v "${PWD}/Webb/settings_archivos.py:/perfil.py:ro" -e PYTHONPATH=/pruebas_host --entrypoint python radiologymodels-ensayo:retorno874 -B /pruebas/probar_881.py
```

Solo durante la instalación autorizada, con `$vm` definido como usuario@servidor, se usa `--instalar $vm` en lugar de `--local $usuario`. Requiere SSH con clave de host conocida y sudo no interactivo. Si ya hay una unidad, directorio público o socket, se detiene. No repetir como método de verificación.

- El lanzador genera de nuevo los SHA-256 con el ZIP de 8.7.5. El instalador compara código y estáticos, comprueba la unidad preparada y fija directamente la ruta del certificado de confianza. Así systemd no necesita leer un archivo de entorno modificable por el usuario.
- La copia de estáticos se prepara en un directorio temporal de `/var/www`. Solo se incorporan los ficheros inventariados. La unidad se crea en exclusiva y se recarga el catálogo de systemd sin recargar Nginx. La prueba comprueba los permisos, el aislamiento y una redirección 301 del nuevo socket antes de ejecutar vistas de Django. La portada y los dos estáticos se comprueban por HTTPS en la web original.
- La única modificación de permisos sobre la instalación anterior afecta a la raíz de `Media`. Se conserva su propietario, se cambia el grupo del propietario por www-data y el modo 0775 por 2750. El bit setgid hace que los nuevos hijos directos hereden el grupo. El proceso de Gunicorn tiene grupo www-data. Los permisos de las 17 subcarpetas y los archivos preexistentes permanecen intactos. Verificar una subida real en una carpeta existente y una nueva al autorizar la edición.

### Verificar sin modificar la VM

```bash
systemctl is-active nginx gunicorn gunicorn-rm
systemctl show gunicorn-rm -p User -p Group -p UnitFileState -p ProtectSystem -p ReadWritePaths
stat -c '%n %U %G %a' ~/webpage/Media /var/www/radiologymodels-rm/static /run/gunicorn-rm/web.sock
sudo -n -u www-data curl -q --noproxy '*' -sSI --max-time 8 --unix-socket /run/gunicorn-rm/web.sock http://radiologymodels.com/ | head -n 1
```

Se esperan tres servicios activos, unidad estática, escritura limitada al directorio del socket en el árbol protegido, modos 2750, 750 y 770 respectivamente y HTTP 301. Tras un reinicio de la VM, comprobar el estado de la unidad privada antes de continuar.

### Volver al estado previo a 8.8.1

Si falla la prueba durante la instalación, se intenta recuperar el grupo y modo iniciales y retirar solo la unidad y la copia nuevas. Ante interrupción o error de recuperación, revisar las rutas antes de actuar. Con una instalación completada y mientras Nginx siga apuntando exclusivamente al servicio original, basta detener `gunicorn-rm.service` para dejar de consumir recursos. Confirmar que la web antigua funciona antes de retirar nada.

Para deshacer también los permisos, comprobar que el propietario sigue siendo el usuario original, que no hay enlaces, que el grupo y modo siguen en www-data y 2750 y que ninguna subida posterior depende de ellos. Restituir únicamente el grupo primario original y el modo 0775 de la raíz, en ese orden. Conservar las copias y apartar la unidad y los estáticos nuevos solo tras comprobar identidad y dependencias. Recargar el catálogo de systemd y verificar nuevamente el HTTPS original. Si ya se ha cambiado el tráfico, aplicar primero el procedimiento de retorno de la sección siguiente.

## Ventana continua de producción · 8.8.2 a 8.8.5

Esta intervención requiere autorización expresa para la base, los datos editoriales, el tráfico y la reapertura. El lanzador `scripts/activar_vm.py` sin `--activar` solo hace el ensayo aislado. Desde PowerShell en `webpage`, definir `$vm` y `$zip` como en 8.7.5.

```powershell
& 'C:\Program Files\Microsoft SDKs\Azure\CLI2\python.exe' -I -B .\scripts\activar_vm.py $vm $zip
```

La opción de producción `--activar` es de un solo uso para el estado previo a las 28 migraciones. No repetirla después de un fallo sin comprobar la etapa. Mantener la consola abierta. La configuración original se cifra antes del cambio de enlace. Conservar su frase fuera de Git y proteger el ZIP web sin cifrar. Las copias anteriores al cambio no incluyen los futuros borradores de producción.

1. **8.8.2.** Comprobar la identidad del servidor con Azure y la conexión antigua, el esquema, el destino del enlace y las dos tareas diarias de las 02:00 UTC. El perfil temporal sirve la aplicación antigua con PostgreSQL en lectura por defecto y el árbol de trabajo protegido. Nginx bloquea el panel, las cookies, la autorización y los métodos distintos de GET y HEAD. Se dejan drenar las solicitudes anteriores. Se toman la copia web y el volcado, se prueba la restauración sin red y se cotejan las tres huellas. Se comparan contadores por tabla y secuencias antes y después. Estos controles no bloquean conexiones administrativas independientes. No editar por otros canales.
2. **8.8.3.** La confirmación de las copias llega por el mismo SSH. Si falta o supera 15 minutos, se cancela antes de escribir. `datos_88.py` contrasta el plan con el catálogo, aplica las migraciones dentro de una transacción PostgreSQL y coteja las filas previas y los 40 valores históricos. La importación tiene su propia transacción durable y diario. Es posible que el esquema esté confirmado y la importación aún pendiente. Conservar la evidencia y revisar el estado antes de reintentar.
3. **8.8.4.** Verificar primero el socket privado. Cambiar a la web nueva con acceso de lectura por HTTPS y comprobar portada, índice, buscador, contacto, TIRADS, Física RM, laboratorio, estáticos, restricciones y rutas privadas. El nombre del enlace existente de la VM se conserva en el gestor instalado. El destino inicial se guarda en `/etc/radiologymodels/enlace.original` y su contenido en `sitio.original`. Ambos son privados.
4. **8.8.5.** Durante el reinicio del trabajador nuevo, el anterior vuelve a atender consultas en lectura. El perfil `operacion_rm` mantiene TLS y permisos y recupera las opciones de correo anteriores desde el archivo privado de la candidata. Se comprueba la configuración sin enviar mensajes. Se ensayan escrituras en una tabla temporal con reversión, un archivo sintético y un subdirectorio temporal. Se comprueban el dispositivo OTP confirmado y la pantalla de acceso. El propietario conserva el segundo factor. Verificar el acceso real manualmente. El sitio normal se abre tras volver a pasar las comprobaciones en lectura. La web nueva queda asociada al arranque de la VM.

### En caso de incidencia

- Antes de modificar el esquema, el supervisor intenta restaurar el enlace original. Si las migraciones ya se han iniciado, intenta volver al perfil anterior con edición cerrada. Revisar la confirmación de retorno, la cabecera de versión, los servicios y los registros. Una desconexión forzada, un reinicio o un error durante el retorno requieren inspección manual.
- Una vez activada la nueva web, utilizar el gestor instalado y las instrucciones de retorno que siguen. No revertir migraciones automáticamente, borrar medios ni sustituir la base. Antes de reabrir el editor histórico, comprobar compatibilidad y las escrituras posteriores a la copia. El retorno HTTP no deshace datos.
- Mantener la instalación anterior para sus tareas y para el retorno. La verificación de servicios no acredita la ejecución de la próxima tarea programada, la entrega de correo ni la autenticación real del propietario. No retirar la instalación anterior en esta fase.

### Estado tras el cambio del 9 de diciembre de 2026

La carpeta local completa es `../Mantenimiento-VM-20261209-195447`. Verificar `resumen.json`, `activacion.json` y los tres archivos SHA-256. Las dos carpetas de los intentos previos de las 19:51 y 19:53 solo contienen la configuración. La copia de las 19:54 es anterior a las migraciones. Para conservar cambios posteriores habrá que incluir la base actual, Media, MediaPrivada, respaldos editoriales, el nuevo servicio y complemento, controles de conmutación y configuración privada. No usar una copia anterior como sustitución directa.

La configuración activa es `/etc/radiologymodels/nueva.conf` en operación y el gestor instalado apunta al nombre de enlace real. La opción de retorno utiliza el Gunicorn original con la edición HTTP cerrada. La instancia de lectura temporal ya no es necesaria. No volver a usar la acción de activación como si fuera el perfil de transición inicial, porque ahora `nueva.conf` permite edición. Comprobar el estado real y preparar una nueva ventana antes de cualquier intervención.

## Observación y recuperación tras la activación · 8.9

Desde PowerShell en `webpage`, usar como `$vm` el destino conocido en formato usuario@servidor. No pegar contraseñas ni líneas de registro. La auditoría resume el diario desde las 18:57:21 UTC del 9 de diciembre, hasta 5.000 líneas por servicio y 20.000 líneas del registro de acceso actual. La rotación puede acortar la muestra. Los contadores de cron acreditan inicios. Comprobar el resultado de cada tarea por separado. La sonda de correo negocia TLS sin autenticar ni enviar.

```powershell
Get-Content -Raw -Encoding utf8 .\scripts\produccion\auditar_89.py | ssh -T -o StrictHostKeyChecking=yes $vm 'cd ~/webpage_nueva/codigo-6f09ee4 && ../entorno/bin/python -B -'
```

La carpeta verificada el 9 de diciembre de 2026 es `../Produccion-VM-20261209-200800`. La copia de 8.9 corresponde al estado inicial con 16 capítulos y 34 fichas privadas. El verificador reconoce dos inventarios, los borradores iniciales y la selección publicada de 15 capítulos y 34 fichas. Revisar los criterios si cambia el contenido. Asignar a `$zip` la ruta del ZIP web anterior y a `$carpeta` la carpeta completa que se desee verificar.

```powershell
$python = 'C:\Program Files\Microsoft SDKs\Azure\CLI2\python.exe'
& $python -I -B .\scripts\copiar_produccion.py --copiar $vm --anterior $zip
# Repetir solo la restauración local, sin SSH, con Docker y las imágenes de ensayo ya instaladas.
& $python -I -B .\scripts\copiar_produccion.py --verificar $carpeta
```

| Pieza | Contenido y función |
|---|---|
| `configuracion/configuracion.rmenc` | Configuración anterior y activa, secretos, dependencias, unidades, complemento, controles de conmutación, programación y Nginx. |
| `activa/instalacion.rmenc` | Código efectivo, estáticos recopilados, MediaPrivada, transferencias y respaldos editoriales existentes. Se compara el código con el manifiesto local y los estáticos con los publicados en la VM. |
| `web/webpage.zip` | Árbol histórico seleccionado y Media compartida. Permanece **sin cifrar**. Proteger la carpeta y el disco. |
| `postgresql/base.rmenc` | Volcado lógico tras el cambio. La prueba restaura en PostgreSQL desechable sin red y comprueba la privacidad, las figuras, las rutas y las referencias. |

Conservar los cuatro directorios, SHA-256, `resumen.json`, la frase en un gestor y el lote local de 8.7.5. Las tres piezas cifradas comparten la frase de esta copia. `instalacion.rmenc` usa el mismo formato de cifrado que la configuración, con inventario propio. La función `restaurar` en `copiar_produccion.py` autentica y lee los archivos sin dejar ZIP privados descifrados en Windows. Para recuperar un servidor, preservar primero el estado dañado, reconstruir el entorno en Linux, recuperar la configuración y los directorios privados con permisos restringidos, restaurar la base en destino aislado y verificar antes de conmutar. No publicar los paquetes ni los controles.

La copia se toma con la web operativa y las lecturas son sucesivas. No es una instantánea del disco ni incluye el sistema operativo, los entornos virtuales, las claves TLS de Let's Encrypt ni la infraestructura de Azure. El ensayo usa ajustes aislados, correo ficticio y las huellas de las rutas de Media. No ejecuta servicios reales de la VM ni reenvía correo.

## Organización de la VM y cron · 8.9.4

| Ruta | Función actual |
|---|---|
| `~/webpage_nueva/codigo-6f09ee4/` | Directorio de trabajo de gunicorn-rm. Incluye la aplicación FISICARM. |
| `~/webpage_nueva/entorno/` | Python 3.12 y dependencias de la web activa. |
| `~/webpage_nueva/codigo-6f09ee4/MediaPrivada/` | Figuras de Física RM servidas mediante Django según la visibilidad de cada capítulo. |
| `~/webpage_nueva/privado/` y `codigo-6f09ee4/.local/` dentro de la instalación nueva | Conexión y correo, transferencias y respaldos editoriales. Mantener fuera del árbol público. |
| `~/Media/` | Directorio real de medios públicos. Django, systemd y ambos perfiles Nginx lo usan directamente desde 8.10.2. |
| `~/webpage/Media/` | Enlace de compatibilidad a `~/Media/`. No es otra copia de las imágenes. |
| `/var/www/radiologymodels-rm/static/` | Estáticos publicados. La recopilación privada está en `~/webpage_nueva/publico/static/`. |
| `/etc/radiologymodels/` y `/opt/radiologymodels/` | Perfiles de Nginx, gestor de conmutación y perfil de operación. |
| `~/webpage/` y `~/webpage/appprojectenv/` | Código y Python 3.8 conservados para retorno y utilidades de copia. El servicio y su socket están deshabilitados. |

Para confirmar el directorio activo desde SSH, ejecutar `systemctl show gunicorn-rm -p ActiveState -p WorkingDirectory`. No mover directorios ni sustituir el entorno antiguo sin revisar las rutas absolutas y probar la recuperación.

Se desactivaron únicamente las dos entradas históricas para `~/gddrive/gdrivecj.py` y `~/webpage/dash_app/views.py`. No se modificaron los programas, los servicios ni la política de Azure. El original y el resultado quedan en `~/.rm-cron-89/` con acceso exclusivo del propietario. No compartir su contenido.

En caso de tener que recuperar exactamente el crontab previo, revisar primero por qué se quiere reactivar las dos órdenes sin archivo. El modo `--restaurar` de `scripts/produccion/cron_89.py` comprueba que no hay cambios posteriores y que los destinos siguen ausentes. Si reaparecen los scripts, revisar manualmente su código y sus rutas antes de autorizar su ejecución. Las pruebas de `probar_cron_89.py` usan un crontab simulado en Docker.

Se conservan la protección automática existente de PostgreSQL en Azure y las carpetas locales previas y posteriores al despliegue. Los archivos de la VM que cambien posteriormente no se sincronizan automáticamente con Windows. La comprobación de la copia de las 20:08 corresponde al estado anterior a publicar capítulos y experimentos.

## Medios independientes y retirada reversible · 8.10

La copia de las 20:08 conserva las rutas anteriores, el estado editorial de borrador y la figura de prueba. En una reconstrucción, recuperar primero esa disposición. Los cambios posteriores deben conciliarse con la base y los medios que se vayan a recuperar. El ensayo no recupera ediciones posteriores a la copia. No ejecutar el simulador de publicación en producción.

Desde PowerShell en `webpage`, con Docker abierto y la frase de la copia en la consola, se puede repetir la recuperación sin crear otra copia:

```powershell
& 'C:\Program Files\Microsoft SDKs\Azure\CLI2\python.exe' -I -B .\scripts\copiar_produccion.py --verificar ..\Produccion-VM-20261209-200800 --publicacion
```

El contenedor sin red restaura el código y PostgreSQL. Lee los archivos de las figuras privadas y comprueba las referencias públicas contra el inventario del ZIP. Reproduce la retirada del capítulo de prueba y la publicación dentro de una transacción desechable. Se esperan diez rutas generales y `rutas_publicacion=137` (15 capítulos, 34 experimentos y 88 figuras). La VM queda fuera del ensayo.

El [control de la VM](produccion/revisar_810.py) resume rutas y estados. La [transición](produccion/transicion_810.py) se envía por entrada estándar con sudo. Usar desde PowerShell en la raíz del proyecto y sustituir el destino por el de la VM:

```powershell
$vm = 'adminuser@SERVIDOR'
gc -Raw -Encoding utf8 .\scripts\produccion\revisar_810.py | ssh -T -o StrictHostKeyChecking=yes $vm 'python3 -B -'
```

Tras el cierre, esperar `active/enabled` en Nginx y gunicorn-rm, e `inactive/disabled` en gunicorn.service y gunicorn.socket. El socket vigente es `/run/gunicorn-rm/web.sock`. La entrada de archivo `/run/gunicorn.sock` puede persistir. Comprobar que `ss -H -xl` registra cero escuchas en esa ruta y que el servicio anterior tiene PID principal cero. No conectar al socket viejo para probarlo. Verificar la ruta de escritura de systemd, los dos alias de medios y la sintaxis de Nginx con el sitio activo.

El inventario calcula el SHA-256 de cada archivo y después el de un JSON con las rutas relativas ordenadas y sus huellas. Se puede comparar con la misma operación sobre las entradas `Media/` de `SHA256.json` del ZIP, quitando el prefijo. Una subida o edición legítima posterior también cambia el resultado. No ejecutar `completar` para repetir la comprobación.

El modo `completar` combina `trasladar` y `retirar`. Solo se usa al partir de la instalación de 8.9 y tras verificar la recuperación. El directorio se intercambia con un enlace en el mismo disco. Los dos perfiles Nginx apuntan directamente a `~/Media` porque bloquean enlaces en la ruta pública. El perfil de Django y la excepción de escritura de systemd usan la misma carpeta. El enlace histórico mantiene el acceso para el código anterior. Se comprueban las huellas de los 1.361 archivos, una imagen por HTTPS y las páginas principales, y después se retira el servicio anterior. No repetir el modo completo tras un fallo. Verificar primero qué etapa terminó.

**Recuperar el servicio histórico sin cambiar el tráfico.** En SSH, ejecutar solo si se necesita el retorno:

```bash
sudo systemctl enable --now gunicorn.socket
sudo systemctl start gunicorn.service
systemctl is-active gunicorn.socket gunicorn.service
```

Comprobar el socket y la compatibilidad con los datos actuales antes de usar el conmutador de la sección siguiente. El perfil anterior cierra la edición y no ofrece Física RM. Conservar los dos árboles de código y el entorno de Python 3.8 para esta contingencia y las herramientas históricas. Para volver únicamente a las **rutas de medios anteriores**, con el sitio nuevo activo y sin ediciones concurrentes, el modo `revertir` de la transición invierte el intercambio y los cuatro archivos de control. Requiere autorización operativa. No restaura datos ni cambia el sitio activo.

## Requisitos para habilitar la conmutación en 8.5–8.8

- Conservar la instalación original y su entorno en la ruta actual. Instalar la candidata en un directorio independiente. Cada versión debe disponer de su propio Gunicorn, socket y árbol de estáticos. Mantener una sola instancia de cada tarea programada. Confirmar las rutas reales en la VM.
- Verificar por separado ambos servicios, con la candidata accesible solo en privado. Preparar dos configuraciones completas de sitio bajo `/etc/radiologymodels/`, llamadas `anterior.conf` y `nueva.conf`. Cada una debe dirigir el proxy y los estáticos al mismo entorno. Mantener certificados, restricciones y rutas de medios. Excluir secretos, respaldos, borradores y medios privados de toda ruta pública.
- Guardar una copia aparte del sitio actual y su enlace. Preparar un único enlace `/etc/nginx/sites-enabled/radiologymodels` a la configuración anterior, sin sitios duplicados. Registrar el nombre DNS canónico sin protocolo en `/etc/radiologymodels/dominio`. Instalar el script revisado en `/opt/radiologymodels/gestionar_version.py`. Todos los directorios y archivos de control deben pertenecer a root y quedar protegidos frente a escritura por grupo y terceros.
- El contrato previsto usa `gunicorn.service` y `gunicorn-rm.service`. Exige HTTPS local con certificado válido, HTTP 200 y una única cabecera `X-RM-Version` con valor `anterior` o `nueva` en la portada y en `/static/radiologymodels-v1.js`. Configurarla en cada ubicación efectiva. La cabecera distingue configuraciones. Verificar además el contenido y la huella de los recursos, el socket y las funciones de cada web. Adaptar el contrato si la VM difiere.
- Ensayar ambos sentidos en un entorno aislado con la configuración definitiva. Verificar compatibilidad de las dos versiones con el esquema migrado, los textos nuevos y los medios. Tomar copias recientes y anotar el instante UTC previo a las escrituras. Si falta alguna garantía, mantener el tráfico en la original.

## Operación futura una vez instalado y probado

Comprobar el enlace, Nginx, el servicio seleccionado y las respuestas HTTPS.

```bash
sudo /usr/bin/python3 -I /opt/radiologymodels/gestionar_version.py verificar
```

Solo durante la ventana aprobada y con los requisitos anteriores cumplidos, activar la candidata.

```bash
sudo /usr/bin/python3 -I /opt/radiologymodels/gestionar_version.py activar --confirmo-compatibilidad
```

Si falla la portada, el acceso, la lectura de artículos, las imágenes o el administrador, y los datos siguen siendo compatibles, recuperar el tráfico de la instalación original.

```bash
sudo /usr/bin/python3 -I /opt/radiologymodels/gestionar_version.py restaurar --confirmo-compatibilidad
```

El cambio sustituye el enlace de forma atómica y prueba Nginx antes de recargarlo. Si la activación falla, intenta recuperar y comprobar la anterior. Al solicitar el retorno se permite que la candidata esté averiada. Si hay un corte de energía o un error durante la recuperación, comprobar el enlace con `readlink -f`, validar la configuración anterior con `sudo nginx -t` y recargar solo tras validarla. Una recarga fallida puede dejar la configuración anterior en memoria aunque el enlace haya cambiado. Si no se puede validar, recuperar la configuración de sitio guardada con asistencia del administrador.

Confirmar desde fuera el inicio, artículos, buscador, imágenes y acceso con OTP. Revisar errores, tareas y escrituras antes de reabrir la edición. El conmutador nunca modifica PostgreSQL, Media ni credenciales.

## Recuperar datos o la máquina

- **PostgreSQL.** Si hubo cambios incompatibles, mantener la web en mantenimiento. Preservar el servidor actual. Restaurar en Azure a otro servidor en un momento UTC anterior al incidente dentro de la ventana disponible. Validar acceso privado, esquema, migraciones, recuentos, usuarios, artículos y referencias a medios. Comparar y reconciliar escrituras posteriores. Cambiar la conexión únicamente tras aprobar el resultado. Conservar el servidor de origen hasta cerrar la incidencia.
- **Medios.** Verificar SHA-256 y extraer en Linux en una carpeta vacía y privada. Hay nombres que solo se distinguen por mayúsculas. Comparar con el inventario y los registros restaurados antes de recuperar archivos concretos. La copia local contiene información sensible y carece de cifrado. No subirla a Git, publicarla ni servirla por Nginx.
- **VM.** Ante pérdida del disco, PostgreSQL externo y la configuración de red de Azure se recuperan por separado. Con la opción elegida, reconstruir sistema, Nginx, certificados, servicios, permisos, secretos, dependencias y programaciones antes de recuperar los archivos. El ZIP local por sí solo no basta.

## Alcance de las pruebas

Las pruebas de `pruebas_version.py` usan enlaces Linux reales y sustituyen los procesos externos por simulaciones. Ejecutarlas únicamente dentro del contenedor desechable de pruebas, como root del contenedor y sin red. No acreditan la configuración real de la VM.

```powershell
docker run --rm --network none --user 0:0 --read-only --tmpfs /tmp -v "${PWD}/scripts:/pruebas:ro" -w /pruebas --entrypoint python radiologymodels-ensayo:py38 -B -m unittest -v pruebas_version
```
