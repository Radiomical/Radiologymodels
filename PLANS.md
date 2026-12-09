# RadiologyModels · Física RM

## Punto de partida

El primer objetivo es que un lector pueda abrir **Física RM**, leer un capítulo y probar la relajación T1 y T2 en la misma página. El laboratorio ofrecerá el mismo experimento por separado. Ambos accesos serán públicos.

La rama de trabajo es `FISICA_RM`, creada desde `main` en `c269782`. La raíz del repositorio es `webpage/`. Consulta [el registro de cambios](CHANGELOG.md) para distinguir lo realizado de las propuestas.

## Cómo trabajaremos

Seguir [AGENTS.md](AGENTS.md) y agrupar subtareas relacionadas en bloques con una sola autorización y una revisión al final. Mantener las explicaciones breves y didácticas.

## Experiencia de edición acordada

En Admin, «Leer capítulo» → «Editar bloques» abre los controles junto a cada bloque. Tiptap se usa en local para texto, epígrafes, referencias y tablas. Django valida el formato en el servidor al guardar y al leer. Imágenes, ecuaciones independientes y experimentos mantienen sus controles propios.

### Ejemplo de una sesión en Django Admin

1. Abrir el capítulo «Relajación magnética» y escribir la introducción con Tiptap.
2. Pulsar «Añadir bloque», elegir «Experimento» y seleccionar «Relajación T1 y T2» por su nombre. El selector solo ofrecerá experimentos registrados. Si solo existe uno, proponerlo por defecto.
3. Colocarlo entre dos explicaciones. Al principio bastará un campo de orden con posiciones espaciadas. Con textos en 10 y 30, el experimento irá en 20.
4. Previsualizar, guardar y publicar. Volver a abrir el capítulo para comprobar que se mantiene el orden.

**Criterio de aceptación.** El administrador puede mover, quitar o reutilizar el experimento sin escribir HTML, JavaScript, rutas ni identificadores. Quitar el bloque de un capítulo conserva el simulador en el laboratorio y en los demás capítulos. Si falta un módulo o el experimento es un borrador, mostrar el problema al editor y evitar su publicación accidental.

### Publicar desde el administrador de producción

1. En «Física RM» → «Experimentos», comprobar «Módulo instalado». Abrir la ficha por su nombre, marcar «Publicado» y guardar. Revisar «Abrir experimento» y el laboratorio en una ventana sin sesión.
2. En «Física RM» → «Capítulos», revisar «Vista previa». Abrir la ficha por el título y, dentro de «Publicación», cambiar «Estado» a «Publicado». Conservar la fecha si ya ha pasado o escoger una fecha y hora UTC. Guardar.
3. Una fecha futura deja el capítulo «Programado». La vista comprueba la hora en cada consulta, sin usar cron. Si Django impide guardar, revisar todos los experimentos vinculados, incluso si se repiten en otros capítulos.
4. Comprobar la biblioteca, las figuras y los simuladores sin iniciar sesión. Para retirar un capítulo, devolverlo a «Borrador». Los experimentos tienen visibilidad propia y pueden compartirse. El administrador actual cambia la publicación ficha por ficha.

## Decisiones de arquitectura

- **Integración.** Aplicación Django `FISICARM`, rutas bajo `/fisica-rm/` y plantillas en `FISICARM/templates/fisicarm/`. Heredar de `base_nav_footer.html`. Conservar `RM.fisicarm`, sus registros y las direcciones `/rm/fisica/<post_id>/`.
- **Contenido.** `Capitulo` ordena los temas y controla su publicación. `BloqueContenido` guarda la posición y el tipo de cada pieza. Cuando el tipo sea experimento, el bloque relacionará el capítulo con un `Experimento` reutilizable. Las referencias bibliográficas tendrán identidad propia. Validar los campos según el tipo de bloque.
- **Seguridad.** Sanear en el servidor el texto enriquecido, validar imágenes y enlaces y mantener la autenticación OTP del administrador. Las claves de experimentos se resolverán mediante un registro cerrado en código. Nunca ejecutar instrucciones ni importar rutas libres procedentes del editor o de un paquete.
- **Simulación.** Funciones puras en `static/fisicarm/js/fisica/`. Controles y gráficos en `static/fisicarm/js/experimentos/`. Usar JavaScript nativo y SVG para las dos curvas iniciales. Cargar cada módulo cuando se necesite y mantener independiente el estado de cada instancia.
- **Ciencia.** Usar el apartado 3 del Word como referencia para la relajación. Registrar por separado texto original, propuesta, motivos, fuentes y decisión del autor antes de modificar afirmaciones científicas. Empezar con datos e imágenes sintéticos. Distinguir T2 intrínseco de T2*.
- **Persistencia.** Git guarda código, pruebas, documentación y migraciones. La base de datos guarda contenido y relaciones con UUID estables. Las figuras de borrador se guardan en `MediaPrivada/fisicarm/<uuid del capítulo>/`, fuera de la ruta pública de imágenes. Respaldar y trasladar esos archivos junto con los datos editoriales. Mantener fuera de Git las bases, multimedia, secretos y paquetes editoriales.
- **Alcance.** Quedan fuera la física aplicada a IA y el resonador virtual integral. Justificar cualquier dependencia nueva antes de incorporarla.

## Fases y comprobaciones

**Estado a 9 de diciembre de 2026.** El autor ha aprobado las 33 actividades del catálogo, la fase 6 y el editor local Tiptap en Física RM. La relajación inicial se cuenta aparte. La propuesta de transición de las aplicaciones históricas está pendiente de revisión.

Las casillas permiten seguir el avance de cada subtarea aunque se autoricen y revisen varias juntas.

### 0. Preparación

- [x] 0.1 Auditar el repositorio y las pruebas de partida.
- [x] 0.2 Acordar la arquitectura, con preferencia por CKEditor y asociación visual de experimentos.
- [x] 0.3 Crear y activar la rama local `FISICA_RM`.
- [x] 0.4 Adaptar las instrucciones locales en `AGENTS.md` dentro del repositorio y conservar el original fuera de Git.
- [x] 0.5 Preparar `PLANS.md`.
- [x] 0.6 Preparar `CHANGELOG.md`.
- [x] 0.7 Revisar con el propietario los tres documentos y registrarlos en el primer commit local de documentación de la rama.

- [x] 0.8 Publicar el commit de documentación `24de660` en `origin/FISICA_RM`.

### 1. Aplicación y navegación

- [x] 1.1 Crear el paquete `FISICARM` y explicar los archivos que genera Django.
- [x] 1.2 Revisar el registro de la aplicación y el efecto de la herencia de configuraciones.
- [x] 1.3 Incorporar rutas con nombre, vista inicial y respuesta pública.
- [x] 1.4 Heredar la plantilla base y añadir la pestaña «Física RM».
- [x] 1.5 Verificar navegación, teclado y anchos de 320, 390, 768 y 1440 px. Probar también una entrada antigua de RM con datos sintéticos.

- [x] 1.6 Retirar el enlace al índice general y reservar la biblioteca en `/fisica-rm/#capitulos`.

**Fase 1 completada.** Portada revisada con el propietario y publicada en la rama de GitHub `FISICA_RM` en el commit `3a67746`.

**Mejora independiente pendiente.** Revisar el encabezado mal cerrado en `templates/entrada_tc.html` que también usa la vista histórica de física RM. Comprobar los artículos de ambas modalidades antes de cambiarlo.

### 2. Editor de capítulos

- [x] 2.1 Diseñar `Capitulo`, generar su migración y verificarla en pruebas. Aplicada también a la SQLite local tras comprobar el respaldo.
- [x] 2.2 Registrar el modelo en Admin con orden, búsqueda y estados de publicación.
- [x] 2.3a Importar los epígrafes del Word como 15 borradores con bloques ordenados y lectura privada desde Admin. Conservar los epígrafes 15 a 34 y la bibliografía en el capítulo final.
- [x] 2.3b Crear formularios de edición de bloques. Comprobar reordenación y eliminación sin colisiones entre posiciones.
- [x] 2.4 Evaluar CKEditor y el saneamiento del servidor. Probar formato permitido y rechazo de contenido ejecutable.
- [ ] Antes del despliegue, sustituir CKEditor 4.17.1 por una versión con soporte. Revisar la compatibilidad con los artículos existentes.
- [x] 2.5 Probar imágenes sintéticas, pies y texto alternativo. Admitir PNG y JPEG privados.
- [x] 2.6 Añadir edición visual de ecuaciones independientes, controles de tabla y bibliografía. Contrastar las fórmulas renderizadas con el Word.
- [x] 2.7 Proteger la vista previa y comprobar que el público no pueda acceder a borradores o publicaciones futuras.

**Tercer commit publicado.** El propietario aprobó la edición de bloques en Django Admin. Se verificó `7cbabb4` en la rama `FISICA_RM` de GitHub.

**Revisión del cuarto commit.** El propietario aprobó las mejoras de figuras, ecuaciones, tablas y bibliografía. Las fórmulas integradas en textos y tablas siguen protegidas mediante marcadores. Las referencias importadas conservan su categoría hasta que el autor las reclasifique. Antes de publicar queda pendiente la revisión científica. Para futuras importaciones, comprobar los símbolos de Word con estilo matemático `bi` antes de aceptar la salida de Office.

### 3. Biblioteca pública

- [x] 3.1 Usar `Capitulo.objects.publicados()` en la portada de Física RM y en las consultas de lectura para excluir borradores y publicaciones futuras. Mostrar los capítulos ordenados y seleccionables por título. Conservar el aviso de biblioteca vacía cuando corresponda.
- [x] 3.2 Abrir cada capítulo en `/fisica-rm/capitulos/<slug>/`. Añadir anterior, siguiente y vuelta a la biblioteca dentro de Física RM. Verificar que la lectura nunca redirija a `/indice/` ni a las entradas de `RM`.
- [x] 3.3 Revisar accesibilidad, legibilidad móvil y carga selectiva de recursos.

**Fase 3 revisada.** El propietario aprobó la vista previa privada y la biblioteca pública del quinto commit local. Desde el listado de capítulos en Admin se puede abrir «Vista previa de la biblioteca» o «Vista previa» en una fila. La vista privada incluye los borradores y las publicaciones futuras con su estado. El sitio público solo presenta los capítulos publicados en fecha. El quinto commit `2b96d5f` está en GitHub.

### 4. Laboratorio

- [x] 4.1 Crear `Experimento` y el registro de módulos permitidos.
- [x] 4.2 Incorporar el selector al bloque de capítulo y validar la relación.
- [x] 4.3 Crear catálogo y vista individual. Comprobar que un experimento sea reutilizable y no se duplique al insertarlo.

### 5. Relajación magnética

- [x] 5.1 Revisar las ecuaciones, condiciones iniciales y unidades con el autor.
- [x] 5.2 Programar y probar la recuperación longitudinal y el decaimiento transversal intrínseco.
- [x] 5.3 Generar puntos, convertirlos a coordenadas SVG y dibujar las curvas.
- [x] 5.4 Añadir controles accesibles, marcador temporal, valores numéricos y reinicio.
- [x] 5.5 Probar capítulo y laboratorio. Verificar que cambiar parámetros no produzca peticiones de red.

Con magnetización normalizada y excitación ideal de 90°, comprobar los valores iniciales 0 y 1, la recuperación de aproximadamente 0,6321 en T1 y la fracción transversal de aproximadamente 0,3679 en T2. Verificar monotonía, límites y parámetros inválidos con tolerancias explícitas.

**Decisión del autor.** El apartado 3 del Word expresa la recuperación general de Mz y el decaimiento de Mxy. Para aislar ambos mecanismos se aprobó el caso ideal tras un pulso de 90° desde el equilibrio. Las fracciones son Mz/M₀ = 1 − exp(−t/T1) y |Mxy|/M₀ = exp(−t/T2). Se excluye T2*. Los parámetros iniciales sintéticos son T1 = 900 ms y T2 = 100 ms. Véase también la [introducción a la RM de Dartmouth](https://geiselmed.dartmouth.edu/radiology/wp-content/uploads/sites/47/2019/04/introduction_to_nmr.pdf#page=15). Se conserva el texto del autor.

**Revisión del sexto commit.** El propietario revisó y aprobó el laboratorio y el simulador de relajación T1 y T2. Se puede probar en `/fisica-rm/laboratorio/relajacion-t1-t2/` y en la vista previa del capítulo 3 antes de T2*. En Admin se elige «Insertar después» → «Experimento». La migración crea la ficha en borrador. Su activación y la asociación con el capítulo 3 se aplicaron solo a SQLite local.

**Sexto commit publicado.** Se verificó `09571e3` en la rama `FISICA_RM` de GitHub.

### Ampliación del laboratorio · Catálogo de experimentos

- [x] Revisar los intercambios disponibles de CEREBRO-FÍSICA, agrupar ejemplos repetidos y contrastar las ubicaciones con el Word. El [catálogo de experimentos](EXPERIMENTOS.md) recoge 33 propuestas con utilidad docente, dificultad y una prueba de referencia por actividad.
- [x] Revisar el catálogo con el propietario y registrar su aprobación para el séptimo commit.
- [x] Publicar el séptimo commit `59ce8ec` y comprobar el identificador de la rama en GitHub.
- [x] Acordar con el autor el bloque E02–E11 y su inserción solo en el capítulo principal de cada actividad.

### E01 · Eco de espín y T2* · Octavo commit

- [x] Cotejar los apartados 3 y 8 del Word y los chats sobre radiofrecuencia y supresión grasa. El autor aprobó el modelo de nueve grupos, los valores iniciales y la inserción en ambos borradores. Ver [modelo y límites](EXPERIMENTOS.md).
- [x] Registrar una ficha reutilizable, separar el cálculo del dibujo y comparar las señales con y sin pulso. La migración 0005 deja la ficha en borrador en instalaciones nuevas.
- [x] Verificar la copia de SQLite, aplicar 0005 y activar la ficha solo en local. Insertar en el capítulo 3 tras la figura (orden 225) y en el 8 antes de Turbo Spin Echo (orden 95).
- [x] Comprobar la independencia de instancias, la convivencia con relajación, la navegación por teclado de los controles y las vistas a 320, 375 y 1280 px.
- [x] Registrar la aprobación del autor tras revisar E01. Para repetir la comprobación en `/fisica-rm/laboratorio/eco-de-espin-t2/`, comparar las fases antes y después del pulso de 180° aplicado a los 40 ms y pulsar «Ver eco». Se espera un 44,9 % con pulso y un 10,2 % sin él. Con dispersión cero las señales deben coincidir.

### E02–E11 · Noveno commit

- [x] Publicar y verificar `844f134` en la rama `FISICA_RM` de GitHub.
- [x] Revisar el Word y los pasajes disponibles de CEREBRO-FÍSICA. Acordar los valores de E02 y los modelos ideales con el autor.
- [x] Separar cada módulo físico y su interfaz. Compartir la plantilla, el panel, las funciones de validación y la FFT para E02 y E07. Sin dependencias nuevas.
- [x] Comprobar el respaldo local, aplicar 0006 y activar diez fichas en SQLite. Añadir diez bloques en los borradores 1, 2, 4, 5, 7, 9 y 10. Se conservan las asociaciones previas de E01 y relajación.
- [x] Comprobar cálculos, permisos, carga de recursos, independencia de instancias y controles en móvil y escritorio.
- [x] Registrar la aprobación del autor tras revisar las diez actividades de la [guía del catálogo](EXPERIMENTOS.md#guía-de-revisión-de-e02e11).

### E12–E21 · Décimo commit

- [x] Confirmar el noveno commit local `642fccb`.
- [x] Revisar Word y chats. El autor aprobó los modelos ideales, la matriz inicial de 260 × 260, la separación de 3,5 ppm, el tensor conocido y la inserción solo en el capítulo principal.
- [x] Añadir adquisición cartesiana, inversa por píxel, TSE, GRE, Ernst, saturación espectral, oposición agua-grasa, dispersión, tensor y campo local.
- [x] Aplicar la migración 0007 tras verificar el respaldo local. Activar diez fichas en SQLite y enlazarlas en los borradores 5, 8, 9, 10 y 11.
- [x] Probar los cálculos, las vistas privadas, la carga selectiva, los controles y la independencia de dos instancias por módulo.
- [x] Registrar la aprobación del autor tras revisar [E12–E21](EXPERIMENTOS.md).

### E22–E33 · Undécimo commit

- [x] Subir los commits noveno y décimo a `FISICA_RM` y verificar la referencia remota.
- [x] Incorporar los doce modelos sintéticos acordados y sus pruebas numéricas.
- [x] Verificar la copia de SQLite, aplicar 0008 y vincular cada ficha solo al borrador principal en los capítulos 8, 10, 11, 12, 13 y 14.
- [x] Comprobar las vistas previas, el teclado, los controles y dos instancias por módulo en escritorio y móvil.
- [x] Registrar la aprobación del autor tras revisar [E22–E33](EXPERIMENTOS.md).

### 6. Transferencia selectiva

**Objetivo.** Trasladar capítulos seleccionados entre instalaciones de Django sin reemplazar PostgreSQL por SQLite. Git distribuye código, módulos y migraciones. Un paquete privado independiente transportará el contenido editorial y sus figuras. Ensayar primero entre dos bases aisladas, sin acceder a la máquina virtual.

**Primer bloque propuesto · Preparar el paquete**

- [x] **6.1 Definir el formato.** El [manifiesto v1](FISICARM/transferencia/manifiesto.py) identifica por UUID cada registro y conserva su SHA-256. Cada archivo de datos incluye ruta relativa, tamaño en bytes y SHA-256 en el manifiesto.
- [x] **6.2 Exportar una selección.** El [comando de Django](FISICARM/management/commands/exportar_fisicarm.py) llama al [exportador](FISICARM/transferencia/exportador.py). Se incluyen solo los capítulos solicitados, sus bloques, fichas vinculadas y figuras. Quedan fuera los estados de publicación, usuarios, credenciales, código y demás aplicaciones.

**Prueba de aceptación superada.** Se trabajó con una copia de SQLite en memoria configurada para solo lectura y copias temporales de las figuras. El capítulo 3 dio 33 bloques, 2 fichas y 2 imágenes. Los capítulos 3 y 8 dieron 157 bloques, 6 fichas y 11 imágenes. E01 se conserva una vez con dos vínculos. Se contrastaron orden, contenido, fórmulas, leyendas, relaciones y bytes de las imágenes. Invertir la selección produjo el mismo ZIP byte por byte. Las huellas de SQLite y las figuras originales se mantuvieron.

#### Cómo repetir la exportación local

Desde `webpage`, comprobar los ID locales en Admin. En este ensayo 3 y 8 son las claves de los capítulos en SQLite. El campo editorial de orden vale 30 y 80. La siguiente orden lee el contenido local y solo escribe el paquete privado.

```powershell
# Generar un ZIP nuevo sin sobrescribir las exportaciones anteriores.
.\.venv\Scripts\python.exe -B -m django exportar_fisicarm --capitulos 3 8 --settings=Webb.settings_local

# Localizar el último ZIP y comprobar su integridad interna.
$zip = Get-ChildItem .\.local\transferencias\fisicarm-3-8-*.zip | Sort-Object LastWriteTime -Descending | Select-Object -First 1
.\.venv\Scripts\python.exe -m zipfile -t $zip.FullName
Get-FileHash -Algorithm SHA256 $zip.FullName
```

En el ZIP, `capitulos.json`, `bloques.json` y `experimentos.json` contienen listas de registros en UTF-8. Cada bloque referencia a su capítulo y, si corresponde, a su experimento por UUID. El campo `imagen` apunta a `imagenes/<sha256>.png` o `.jpg`. La misma imagen solo se guarda una vez. Los campos opcionales de relación o imagen sin valor se representan con `null`.

En `manifiesto.json`, `formato` vale `fisicarm`, `version` vale 1 y `registros` agrupa las huellas por colección y UUID. Se calcula cada huella sobre el JSON UTF-8 del registro con claves ordenadas, sin espacios de separación y sin escapar caracteres Unicode. La lista `archivos` cubre los tres JSON de datos y las imágenes. El manifiesto no se incluye a sí mismo.

Los ZIP de `.local/transferencias/` están excluidos de Git y **no están cifrados**. Conservarlos en privado. La huella comprueba integridad al compararla con una referencia de confianza. No autentica al remitente. El registro de la última base común corresponderá al destino tras una importación exitosa en 6.4. Una exportación aislada nunca demuestra que el destino haya recibido los cambios.

**Segundo bloque · Revisar el destino sin escribir**

- [x] **6.3 Generar una vista previa.** El [comparador](FISICARM/transferencia/simulacion.py) identifica altas, coincidencias, cambios y conflictos por UUID. Reconoce las fichas de las migraciones independientemente de su visibilidad. Avisa de fichas modificadas compartidas con otros capítulos, contenido público afectado y bloques adicionales que se conservarían.
- [x] El [lector](FISICARM/transferencia/lector.py) verifica el ZIP en memoria antes de consultar el destino. Comprueba versión, rutas, tamaños, SHA-256, UUID, relaciones, módulos, HTML, MathML e imágenes. El comparador detecta colisiones de slug, módulo y posición. Se verificó la ausencia de escrituras también con paquetes inválidos.
- [x] El autor revisó y aprobó el informe antes del decimotercer commit.

#### Cómo simular una importación

Desde `webpage`, seleccionar el paquete de los capítulos 3 y 8 generado anteriormente. Usar el [comando](FISICARM/management/commands/importar_fisicarm.py) con `--simular` para consultar sin guardar. Se puede añadir `--detalle` para ver también los UUID de altas y coincidencias.

```powershell
# Mostrar el paquete elegido antes de compararlo con la SQLite local.
$zip = Get-ChildItem .\.local\transferencias\fisicarm-3-8-*.zip | Sort-Object LastWriteTime -Descending | Select-Object -First 1
$zip.FullName
.\.venv\Scripts\python.exe -B -m django importar_fisicarm $zip.FullName --simular --settings=Webb.settings_local
```

| Destino de ensayo | Altas previstas | Coincidencias | Conflictos |
|---|---|---|---|
| SQLite recién migrada | 2 capítulos y 157 bloques | 6 fichas | 0 |
| Copia de la SQLite de origen | 0 | 2 capítulos, 157 bloques y 6 fichas | 0 |

Un UUID nuevo es un alta si no ocupa una clave ajena. Un registro idéntico es una coincidencia. Si el contenido difiere y no hay base común confirmada, el comando indica los campos en conflicto y termina con un código de error. Una edición posterior al ensayo puede cambiar estos resultados. La base común procede exclusivamente del historial confirmado en el destino.

La vista previa admite el formato v1 generado por el exportador, con JSON canónico y entradas ZIP sin compresión. Como límites de lectura se han elegido 256 MiB por ZIP y 32 MiB por entrada. Un archivo fuera de esos límites se rechaza. La simulación no extrae el ZIP ni guarda el informe en el destino. Las comprobaciones de integridad no sustituyen la verificación de procedencia.

**Tercer bloque · Aplicar y recuperar en aislamiento**

- [x] **6.4 Aplicar solo el informe revisado.** La [aplicación](FISICARM/transferencia/aplicacion.py) contrasta el código de revisión con el ZIP y el destino dentro de una transacción. Crea borradores, conserva los registros ausentes del paquete y bloquea cambios en capítulos públicos o programados, fichas públicas y fichas que afecten a capítulos públicos. No hay opción para saltar estos bloqueos.
- [x] Respaldar registros y figuras, preparar imágenes temporales con nombres nuevos y confirmar las huellas de cada UUID en la misma transacción. Se probaron fallos antes y después de copiar las imágenes y se comprobó la recuperación.
- [x] El autor revisó y aprobó el resultado de 6.4 antes del decimocuarto commit.

#### Cómo revisar 6.4 sin cambiar la SQLite editorial

Desde `webpage`, ejecutar las [pruebas de aplicación](FISICARM/test_aplicacion.py) sobre una base de ensayo desechable y carpetas temporales.

```powershell
# Incluye alta de borradores, conflictos, respaldo, fallos y reintento.
.\.venv\Scripts\python.exe -B -m django test FISICARM.test_aplicacion --settings=Webb.settings_test --noinput -v 2
```

La [migración 0009](FISICARM/migrations/0009_base_transferencia.py) crea la tabla de huellas confirmadas. Solo se ejecutó en bases de ensayo. Sin esa tabla se puede simular, pero el comando avisa y no facilita código para aplicar.

En un destino de ensayo ya migrado, revisar primero el informe de `--simular --detalle`. Solo si procede, el mismo comando admite `--aplicar --revision <código>` en lugar de `--simular`. El código vincula los bytes del ZIP, el destino, su estado editorial, el historial y el resultado revisado. No acredita la identidad del operador. Si se detectan diferencias, volver a simular y revisar antes de decidir. La primera confirmación registra también las coincidencias que aún no tienen base.

#### Recuperación de una operación interrumpida

Antes de cambiar registros, se crea una carpeta privada `.local/transferencias/respaldo-<UUID>/`. Contiene `registros.json` con el estado anterior del ámbito consultado, las figuras originales y `operacion.json` con las altas, las rutas antiguas y nuevas, la revisión y el identificador de operación. Mantener el respaldo fuera de Git y de rutas públicas. No es una copia completa del sitio.

Ante una excepción controlada se revierte SQL, incluido el historial, y se retiran los archivos recién creados si se puede descartar que se confirmase la operación. Los originales nunca se sobrescriben. Tras una caída abrupta o una confirmación incierta, conservar los archivos y comprobar el UUID de operación en el historial y las referencias actuales de los bloques antes de intervenir. Una importación posterior puede haber reemplazado esas huellas. No restaurar el JSON a ciegas ni eliminar un archivo referenciado. La recuperación automática tras un corte del proceso y la validación en PostgreSQL no se han ensayado.

#### Verificación integral de la transferencia

- [x] **6.5 Verificar el resultado.** Se importaron y reimportaron los 16 capítulos, incluidos el 3 y el 8. Se contrastaron el paquete reexportado, las vistas privadas, los permisos, los archivos y los registros de otras aplicaciones. El procedimiento de recuperación se describe en el apartado anterior.
- [x] El autor revisó y aprobó el ensayo integral antes del decimoquinto commit.

Desde `webpage`, ejecutar el [ensayo integral](scripts/verificar_transferencia.py) con el entorno del proyecto. Requiere la SQLite editorial local, sus figuras y una biblioteca de capítulos en borrador. El script usa `Webb.settings_test`, abre el fichero SQLite de origen en modo de lectura y trabaja sobre copias en memoria. Los usuarios de prueba, las sesiones OTP y el destino son desechables. No se conserva el ZIP del ensayo.

```powershell
# Comparar las respuestas de Django, las figuras y las dos aplicaciones del paquete.
.\.venv\Scripts\python.exe -B -m scripts.verificar_transferencia
```

| Comprobación | Resultado del 9 de diciembre |
|---|---|
| Registros editoriales | 16 capítulos, 1088 bloques y 34 fichas, con 1138 huellas confirmadas |
| Desglose de bloques | 826 de texto, 56 epígrafes, 89 figuras, 32 tablas, 50 ecuaciones y 35 vínculos a experimentos |
| Segunda aplicación tras una nueva simulación | La instantánea SQLite y el inventario de archivos y respaldos permanecieron idénticos |
| Reexportación | Mismos bytes del ZIP, incluidas las imágenes y el MathML |
| Acceso | 16 artículos y 89 figuras comparados con OTP. Sin acceso anónimo a borradores, imágenes ni fichas privadas |
| Aislamiento | 69 tablas externas y 404 filas intactas en el destino de ensayo recién migrado |

El origen tiene las fichas del laboratorio activas y el destino conserva sus fichas en borrador. El ensayo comprueba los enlaces públicos y los avisos privados correspondientes antes de excluirlos de la comparación del artículo. También compara las rutas de los módulos. Revisa las respuestas HTML de Django, sin ejecutar JavaScript ni comparar capturas de pantalla.

En un segundo ensayo puntual se preparó una réplica en memoria de la SQLite local con los datos de las demás aplicaciones. Tras las dos importaciones, las 504 filas de las 69 tablas externas conservaron sus huellas, incluidas las 58 entradas de TC. El script reproducible utiliza un destino recién migrado y un registro sintético de la sección histórica de RM. Los recuentos pueden cambiar a medida que se edite el origen.

Revisar el resultado de cada bloque con el autor. La publicación y el despliegue en la máquina virtual se decidirán por separado.

### 7. Validación previa a producción

- [x] 7.1 Ejecutar regresión, pruebas numéricas, seguridad editorial, accesibilidad y rendimiento en local.
- [x] El autor revisó y aprobó el resultado de 7.1 antes del decimosexto commit.
- [x] 7.2 Probar con PostgreSQL aislado y comprobar la distribución de estáticos y módulos.
- [x] El autor revisó y aprobó el ensayo 7.2 antes del decimoséptimo commit.
- [x] 7.3 Auditoría de solo lectura completada con riesgos abiertos. PostgreSQL tiene copias automáticas. No se ha acreditado la recuperación del disco de la VM.
- [x] 7.4 Ampliar las pruebas y guardar una referencia visual y funcional previa a la actualización.
- [x] El autor revisó la auditoría y la referencia de regresión antes del decimoctavo commit.
- [x] 7.5 Reproducir la web histórica en Linux aislado con PostgreSQL 18.6, datos sintéticos y servicios externos simulados. Verificar la copia puntual de los archivos.
- [x] El autor revisó la réplica 7.5 y sus diferencias antes del decimonoveno commit.
- [x] 7.6 Ensayar Python 3.12 en la copia conservando inicialmente Django 4.2.11 para aislar incompatibilidades.
- [x] El autor revisó la comparación 7.6 antes del vigésimo commit.
- [x] 7.7 Ensayar el último parche compatible de Django 5.2 LTS y verificar las aplicaciones existentes.
- [x] El autor revisó la comparación 7.7 antes del vigesimoprimer commit.
- [ ] 7.8 Integrar Física RM en el ensayo y resolver la licencia y la actualización del editor.
  - [x] 7.8.1 Integrar la rama en la réplica con Python 3.12.16 y Django 5.2.20.
  - [x] 7.8.2 Comprobar la transferencia, la lectura, los permisos, OTP y el laboratorio.
  - [x] El autor revisó ambos ensayos antes del vigesimosegundo commit.
  - [ ] 7.8.3 Ensayar la transición de CKEditor a Tiptap.
    - [x] Auditar los usos, comprobar el formato de los contenidos locales y comparar alternativas.
    - [x] El autor eligió Tiptap autoalojado con extensiones abiertas y sin licencias de pago.
    - [x] Integrar Tiptap en Física RM y ensayar el alta, la edición y la reapertura en una copia.
    - [x] El autor revisó el editor local antes del vigesimocuarto commit.
    - [x] 7.8.3.5 Diagnosticar los artículos locales y proponer la transición para las aplicaciones históricas.
    - [x] Autorizar el piloto en Física de TC y publicar el commit 25 de diagnóstico.
    - [x] 7.8.3.5.1 Inicializar por separado cada editor. Comprobar dos campos de TC y ocho sintéticos.
    - [x] 7.8.3.5.2 Crear y reabrir entradas locales de Física de TC con Tiptap.
    - [x] 7.8.3.5.3 Proteger los textos y archivos históricos al editar metadatos.
    - [x] Aprobar el piloto y publicar el commit 26 en FISICA_RM.
    - [ ] Probar aparte la sustitución de archivos históricos.
    - [x] 7.8.3.5.4 Implementar y ensayar la conversión voluntaria con copia, comparación y restauración en Física TC.
    - [x] Revisar la comparación y los límites de restauración y publicar el commit 27.
    - [x] 7.8.3.5.5 Evaluar la extensión por modelo y aplicación con muestras propias.
    - [x] Aprobar el informe y publicar el commit 28 en FISICA_RM.
    - [x] 7.8.3.5.5.1 Activar altas y reaperturas locales en TC y el blog, con históricos protegidos.
    - [x] 7.8.3.5.5.2 Adaptar respaldos y formatos. Extender las altas locales a los demás formularios registrados.
    - [x] 7.8.3.6 Ensayar la retirada de CKEditor 4 en la réplica con Django 5.2.
    - [x] Revisión del autor y publicación del commit 29 en FISICA_RM.
    - [ ] Decidir por separado la retirada definitiva y el tratamiento del HTML no compatible.
- [x] 7.9 Ensayar el despliegue y la recuperación en la copia.
- [x] Publicar el ensayo 7.9 en el commit 30 y avanzar hasta la integración en Git. El despliegue sigue pendiente.

#### Auditoría local 7.1

Se generaron 52 páginas con el cliente de Django en una copia en memoria. Se activaron allí temporalmente los capítulos y fichas para comprobar las rutas públicas. Chrome 158 abrió las respuestas con recursos locales y sin acceso a servicios externos. La base editorial no se modificó.

| Comprobación | Resultado |
|---|---|
| Regresión | 74 pruebas de Django y 52 de cálculo. La transferencia integral conservó el ZIP y las vistas entre el origen y el destino del ensayo de ida y vuelta. |
| Seguridad editorial | Se rechazan anidamientos de más de 64 niveles antes de serializar el HTML. Se probaron enlaces ofuscados, atributos ejecutables, declaraciones XML y conservación de MathML con el editor desactivado. |
| Accesibilidad | 52 páginas a 320, 375 y 1280 píxeles. En las 156 cargas finales, axe-core 4.14.1 no detectó infracciones en las reglas automatizadas WCAG A y AA ejecutadas. Sin desplazamiento horizontal de página. |
| Teclado | Se verificaron el primer deslizador y el reinicio en las 34 fichas. Se desplazaron 14 fórmulas anchas a 320 píxeles y 8 a 375. No se observaron peticiones fetch o XHR al ajustar esos controles. |
| Rendimiento | Una consulta SQL para portada, laboratorio y cada ficha. Dos por capítulo. Con tres peticiones por ruta, la mediana de las medianas de generación fue de 5,61 ms en los 16 capítulos y 0,92 ms en las 34 fichas. |

Las mediciones de generación excluyen red, descarga de imágenes y ejecución del navegador. Las pruebas numéricas comprueban los modelos docentes, incluida la anulación de nueve fases equiespaciadas y su recuperación en TE. Falta la revisión científica independiente. La auditoría automática tampoco sustituye la evaluación manual con lectores de pantalla o en dispositivos físicos.

**Revisión manual.** En el capítulo 15, recorrer con Tab las referencias y comprobar que el foco llega al texto visible. En el 14, estrechar la pantalla a 320 píxeles y desplazar una fórmula larga con las flechas. En E01, acortar TE, pulsar «Reiniciar» y verificar TE de 80 ms, T2 de 100 ms y el instante previo al pulso de 180° a los 40 ms.

**Decisiones antes de producción**

- [ ] Tiptap sustituye al editor local de Física RM. Las otras ocho aplicaciones siguen dependiendo de CKEditor 4.17.1. Antes de desplegar, revisar su retirada y comprobar los artículos existentes. Véase la auditoría 7.8.3.
- [ ] Planificar por separado la actualización del Django 4.2.11 fijado en las dependencias comunes. Según el [calendario oficial de Django](https://www.djangoproject.com/download/), la rama 4.2 terminó su soporte el 7 de abril de 2026. Comprobar la compatibilidad con OTP, el editor y las aplicaciones existentes antes de desplegar.

#### Ensayo aislado 7.2

[El verificador](scripts/verificar_postgresql.py) lee SQLite en modo de solo lectura y trabaja con una copia en memoria. Exporta únicamente el paquete de Física RM. Un segundo proceso aplica las migraciones a PostgreSQL en un contenedor local de Docker Desktop para Windows. Usa un puerto aleatorio en `127.0.0.1`, una contraseña efímera y datos en memoria. No requiere credenciales de la VM. Las figuras y los estáticos del destino se escriben en un directorio temporal.

| Comprobación | Resultado local del 9 de diciembre |
|---|---|
| PostgreSQL 16.16, imagen `postgres:16-bookworm` | Migraciones aplicadas. Las 74 pruebas de Django pasaron en PostgreSQL y también en SQLite. Pasaron las 52 pruebas de cálculo en Node. |
| Otra conexión mantiene un bloqueo de escritura | La importación se detuvo con `55P03` sin crear capítulos ni huellas. Tras liberar el bloqueo se aplicó correctamente. |
| Transferencia y repetición | 16 capítulos, 1.088 bloques, 34 fichas y 1.138 huellas. Sin cambios en 69 tablas externas. Segunda aplicación sin escrituras. Coincidieron el contenido reexportado, las vistas normalizadas con OTP y las 89 figuras. |
| Distribución local | `collectstatic` copió los 80 archivos de Física RM sin alterar sus bytes. Se comprobaron los recursos declarados y los enlaces de importación `from` hasta el cálculo de los 34 módulos. |

**Repetición desde `webpage` en PowerShell.** Cerrar la edición de borradores durante el ensayo. Iniciar Docker Desktop en modo Linux. En este equipo se dejó el controlador de Windows ya declarado en las dependencias de producción dentro de `.local/qa72-driver`. Si falta, para Python 3.11 de 64 bits se puede preparar con `py -m pip install --only-binary=:all: --no-deps --python-version 3.11 --platform win_amd64 --target .local\qa72-driver psycopg2-binary==2.9.11`.

```powershell
$previo = $env:PYTHONPATH
try {
    $env:PYTHONPATH = (Resolve-Path .\.local\qa72-driver).Path
    .\.venv\Scripts\python.exe -B -m scripts.verificar_postgresql
} finally {
    $env:PYTHONPATH = $previo
}
```

Comprobar el resultado de las pruebas, el mensaje de retirada del contenedor y `OK. Origen intacto.` El comando `docker --context desktop-linux ps -a --filter name=ensayo_rm_` debe mostrar solo la cabecera.

**Resultado de 7.3.** Se confirmó PostgreSQL 18.6 desde Django y la ruta de Nginx para estáticos. En [la configuración base](Webb/settings.py), `STATIC_ROOT` apunta a `static/`, que contiene archivos originales del repositorio. El ensayo usa esa carpeta como fuente y recoge los archivos en otra carpeta vacía. Evitar `collectstatic --clear` sobre los originales. Queda por contrastar la configuración efectiva completa antes de desplegar.

#### Auditoría de la VM 7.3

**Alcance del 9 de diciembre de 2026.** El autor aportó el diagnóstico SSH. Tras completar el segundo factor, se identificó la suscripción que contiene la máquina por nombre e IP y el servidor PostgreSQL del mismo grupo de recursos. Se consultó Azure en modo de solo lectura. No se han registrado proveedores, creado copias ni restaurado recursos.

- [x] Comprobar si se puede identificar la revisión con Git en la carpeta abierta. No se puede deducir el commit desplegado. Comparar las huellas SHA-256 de archivos seleccionados con `main` y revisar las diferencias antes de proponer una transferencia. Conservar la instalación actual sin inicializar Git en ella.

- [x] Comprobar la [portada](https://radiologymodels.com/) y el [índice](https://radiologymodels.com/indice/). Ambos enlazan `radiologymodels-v1.js` y `assets/css/radiologymodels-v1.css` bajo `/static/`. Los dos recursos dieron 200 a través de Cloudflare con tipos JavaScript y CSS correctos. La ruta `/fisica-rm/` dio 404.
- [x] Comparar los recursos públicos con el repositorio. El JavaScript coincide con `main.js` al normalizar los saltos de línea. El CSS público carece de las reglas de página activa y centrado móvil de esta rama y de reglas de artículos ya presentes en `main`. Revisar la plantilla instalada y preparar una versión nueva de los recursos conservando la anterior para poder volver atrás. Evitar sustituir en bloque `static/`.
- [x] Gunicorn y Nginx activos. La unidad de Gunicorn tiene `WorkingDirectory=/home/adminuser/webpage`, usuario `adminuser` y grupo `www-data`. Git no reconoce ese directorio. La partición dispone de 42 GiB libres según `df -h`.
- [x] Confrontar las cuatro huellas aportadas por el autor con `main` en `c269782`. La de `Webb/urls.py` coincide con la versión CRLF. La plantilla `templates/base_nav_footer.html` coincide byte por byte con la de `RadiologyModels-diseno-v1.zip`, al igual que las respuestas públicas de `radiologymodels-v1.js` y `radiologymodels-v1.css`. Conservar el ZIP como referencia del diseño. Los archivos `static/main.js` y `static/assets/css/style.css` de la VM difieren de los de GitHub incluso comparando LF y CRLF. La portada y el índice solicitan los recursos con sufijo v1. Esto no identifica la revisión completa de la aplicación.
- [x] Las directivas leídas en `sites-enabled` resuelven `/static/` en la carpeta `static/` del proyecto y `/img/` en `Media/`. Ambas carpetas son de `adminuser:adminuser` con modo 0775. No existen todavía `MediaPrivada/` ni `.local/`. Mantenerlas fuera de las raíces públicas y revisar los permisos antes de importar.
- [x] Ubuntu 20.04.4 LTS. El Python del sistema es 3.8.10 y el ejecutable de `appprojectenv` apunta a `/usr/bin/python3.8` (Django 4.2.11). En local se usa Python 3.11.18. En una comprobación local con 3.8.10 compilaron los 34 archivos Python de Física RM, pero faltan `str.removeprefix`, `str.removesuffix` y `Path.is_relative_to`, usados en [lectura](FISICARM/lectura.py), [validación](FISICARM/transferencia/lector.py) y [exportación](FISICARM/transferencia/exportador.py).
- [x] Los metadatos `Requires-Python` de nueve versiones instaladas y fijadas en `requirements-lock.txt` excluyen 3.8.10 (asgiref, click, MarkupSafe, packaging, Pillow, setuptools, soupsieve, sqlparse y tenacity). Esto impide reproducir el conjunto local exacto bajo 3.8. Adaptar solo los tres métodos no demuestra compatibilidad del proyecto.
- [x] Confirmado Python 3.8.10 en `appprojectenv`. Su lanzador de Gunicorn apunta a ese Python. El inventario de la VM contiene 102 paquetes y `pip check` no detectó requisitos rotos. Los 47 de la instalación local están presentes en la VM, 29 en la misma versión y 18 en otra. Hay 55 adicionales en la VM. La comparativa completa se conserva fuera de Git en `.local/comparativa-vm-20261209.txt`.
- [x] La unidad de Gunicorn apunta a `appprojectenv/bin/gunicorn`. Su lanzador usa el Python 3.8.10 de ese entorno. La lectura directa de `/proc` no devolvió la ruta. Mantener un solo entorno activo para toda la web. No sustituir el Python del sistema.
- [x] `secrets/.env` y `Webb/secrets/.env` coinciden en `DB_HOST`, `DB_NAME` y `DB_USER`. El puerto no se confirmó. Los dos archivos tienen modo 0664, que permite lectura a otros usuarios si pueden atravesar los directorios. La comparación no verifica variables inyectadas por el servicio ni contraseñas.
- [x] El aviso inicial de Nginx comparaba `root` con el directorio privado sin tratar el prefijo `location /static/`. El [diagnóstico corregido](scripts/auditar_vm.py) resuelve `static/` para ese bloque y `Media/` para el alias `/img/`. Las reglas observadas no prueban exposición de contenido privado. Revisar inclusiones, enlaces y acceso efectivo antes de crear los almacenes privados.
- [x] `SHOW server_version` desde `manage.py` devolvió PostgreSQL 18.6 en un destino remoto de Azure. El cliente local es 12.22. El ensayo 7.2 se hizo en 16.16 y en 7.4 se repitió en 18.6 aislado.
- [x] En la VM se analizaron 171 archivos Python sin omisiones ni coincidencias con los módulos buscados. Dos tareas del usuario hacen referencia al proyecto o al entorno. El filtro de cron devolvió dos menciones de Python y dos de «drive». Esto no acredita una copia en Drive ni su contenido. No se hallaron temporizadores de systemd con los nombres de copia buscados.
- [x] Revisar retención, puntos de recuperación y discos en Azure. Las consultas y limitaciones se detallan a continuación.
- [x] Documentado el procedimiento de recuperación. No consta un ensayo de restauración de producción.
- [ ] Antes de actualizar, identificar qué hacen las dos tareas, verificar copias externas de los medios y la configuración, comprobar las migraciones efectivas y los permisos privados y ensayar la restauración en un destino aislado.

**Dependencias y control de recuperación**

En los 210 archivos Python versionados examinados no se detectó una importación directa por nombre de los 55 paquetes adicionales. Gunicorn arranca desde un ejecutable y Django carga el adaptador PostgreSQL mediante su backend. El inventario incluye `psycopg2` y `psycopg2-binary`; verificar en la réplica qué distribución proporciona el módulo antes de seleccionar una sola. Dash aparece en configuración, middleware y rutas, sin aplicaciones Dash identificadas en el código versionado. Los scripts externos, las dependencias transitivas y los trabajos programados requieren inspección en la VM. No deducir de un análisis estático que sea seguro retirar paquetes.

**Resultado de las consultas de Azure del 9 de diciembre de 2026** (horas de Madrid)

| Recurso | Evidencia | Implicación |
|---|---|---|
| PostgreSQL flexible | Siete copias completas automáticas del 3 al 9 de diciembre. Retención de siete días. Última copia completada el 9 a las 08:48:46. Punto recuperable más antiguo comunicado el 3 a las 08:45:37. Copia georredundante desactivada. | La ventana se desplaza. La hora de la copia completa no delimita por sí sola el último instante recuperable. La restauración puntual crea otro servidor. |
| Máquina virtual | Disco de sistema Premium LRS de 64 GiB sin discos de datos asociados. La opción de eliminación del disco es `Delete`. | Eliminar la VM puede eliminar también el disco. El contenido de `Media/`, el código instalado, las tareas y la configuración requieren protección independiente de PostgreSQL. |
| Protección visible | Sin almacenes de Recovery Services o Backup, instantáneas ni colecciones de puntos de restauración visibles. Los proveedores de ambos servicios figuran sin registrar. La comprobación directa de protección devolvió `ProviderNotRegistered`. | No se pudo acreditar una copia recuperable de la VM. No se descartan respaldos realizados por otro mecanismo. |

Evidencia local sin identificadores en `.local/auditoria-azure-73-20261209.json`, excluida de Git. Se consultaron `az postgres flexible-server show`, `backup list` del servidor, `az vm show`, `az backup vault list`, `az snapshot list`, los recursos y los proveedores. Véanse la [restauración de PostgreSQL](https://learn.microsoft.com/en-us/azure/postgresql/backup-restore/concepts-backup-restore) y la [protección de máquinas virtuales](https://learn.microsoft.com/en-us/azure/backup/backup-azure-arm-vms-prepare).

Ante una reversión, impedir escrituras mientras se determina el último estado coherente. Si el esquema es compatible, volver al código, entorno y estáticos anteriores. Si no lo es, conservar el estado actual y ensayar la recuperación de la base y los medios del mismo intervalo en destinos separados. Revisar las escrituras posteriores al punto elegido antes de redirigir tráfico. Exigir comprobación del acceso OTP, recuentos, referencias de imágenes y navegación, y aprobación del responsable. No se ha restaurado ni modificado ningún recurso de Azure.

**Secuencia de actualización planteada en 7.3.** Véanse los resultados locales de 7.8 y 7.9 y los límites para producción.

1. Identificar las diferencias del código desplegado respecto a GitHub y los procesos que usan el entorno, incluidos trabajos programados. Revisar Gunicorn, los dos paquetes que aportan `psycopg2`, las integraciones con Google y los módulos de datos y PDF. No retirar paquetes por su ausencia del entorno local. Comprobar la cobertura de seguridad de [Ubuntu 20.04](https://ubuntu.com/20-04).
2. Reproducir la web actual en Linux aislado con PostgreSQL 18 temporal, datos sintéticos, almacenamiento separado y servicios externos simulados. Sin secretos, correo real ni acceso a la base activa. Comparar primero las aplicaciones existentes, con los recursos de diseño v1. La referencia local en 3.11.18 y Django 4.2.11 pasó 74 pruebas de Django (67 de Física RM y 7 generales) y 52 de cálculo. Las generales incluyen 17 rutas y seis vistas de artículos. No equivalen a probar todos los flujos de producción.
3. Ensayar Python 3.12 con Django 4.2.11 solo para aislar el cambio de intérprete. Resolver las dependencias necesarias en la copia y ensayar después el último parche de Django 5.2 LTS. Ambas ramas [admiten 3.12](https://docs.djangoproject.com/en/5.2/faq/install/). Mantener un único entorno activo para toda la web. Integrar Física RM en el ensayo después de validar el resto.
4. Exigir que arranque Gunicorn, que pasen las pruebas y que funcionen navegación, búsqueda con resultados, formularios, cálculos interactivos, artículos e imágenes, Admin con OTP, edición, portal y errores externos. Comparar capturas de móvil y escritorio. Verificar las migraciones, estáticos y permisos con restauración en la copia. Ante cualquier fallo sin explicar, detener el cambio.
5. Antes de plantear un despliegue, confirmar copias recuperables de datos y medios, conservar la versión anterior del código y del entorno y ensayar la vuelta atrás con un esquema compatible. Cambiar solo el intérprete no revierte migraciones. Revisar el resultado con el autor.

**Diagnóstico inicial.** Ejecutar [auditar_vm.py](scripts/auditar_vm.py) sin sudo desde la carpeta que contiene `manage.py`. En PowerShell, una vez confirmados el alias SSH y la ruta absoluta de la aplicación, se puede enviar por la entrada estándar sin instalarlo en el servidor.

```powershell
$destino = Read-Host 'Usuario y host SSH confirmados'
$proyecto = Read-Host 'Ruta absoluta del proyecto en la VM'
if ($proyecto -notmatch '^/[a-zA-Z0-9._/-]+$') { throw 'Revisar la ruta antes de continuar' }
$anterior = $OutputEncoding
try {
    $OutputEncoding = [System.Text.UTF8Encoding]::new($false)
    Get-Content -Raw -Encoding utf8 .\scripts\auditar_vm.py | ssh -o StrictHostKeyChecking=yes -- $destino "cd '$proyecto' && appprojectenv/bin/python -B -"
} finally {
    $OutputEncoding = $anterior
}
```

El diagnóstico compara la presencia e igualdad de cuatro variables, clasifica tareas por palabras clave y consulta servicios y rutas. No imprime valores de variables ni órdenes de cron. Interpreta prefijos simples de Nginx y puede incluir directivas de otros bloques del mismo fichero. Se comprobaron diez casos de rutas en Linux local. La versión ejecutada inicialmente en la VM no distinguía el prefijo de `root` ni clasificaba las tareas por indicadores.

#### Regresión y referencia visual 7.4

[Las ocho pruebas adicionales](cuestionario/test_regresion.py) cubren once rutas históricas, señal de creación de categorías, páginas de resultados, búsquedas con y sin servicios externos, contacto con correo en memoria y edición con OTP. El ensayo de Admin crea un caso sintético, sube un PNG temporal, comprueba los bytes y el HTML guardados y elimina el registro de prueba. Verifica los recursos de CKEditor y el formulario del servidor. Queda fuera la escritura manual en el editor de navegador.

| Evidencia del 9 de diciembre | Resultado |
|---|---|
| Django 4.2.11 sobre Python 3.11.18 | Las mismas 82 pruebas pasaron en SQLite y PostgreSQL 18.6. Sin cambios de migraciones. Pasaron 52 pruebas numéricas de Node. |
| [Ensayo PostgreSQL](scripts/verificar_postgresql.py) | 1.138 huellas, 69 tablas externas intactas, 80 estáticos, 34 módulos y reimportación sin cambios. Se mantuvo la opción anterior de PostgreSQL 16. |
| [Vistas sintéticas](scripts/referencia_web.py) y [Chrome](scripts/referencia_web.cjs) | 18 rutas locales y seis públicas a 390 y 1.440 px. Las 48 comprobaciones pasaron. Hay 52 imágenes al incluir los avisos de cookies. |

Las galerías locales quedan en `.local/local74-qhtwqU/index.html` y `.local/publica74-AGlJSD/index.html`, fuera de Git. Cada ejecución crea otra carpeta. Las páginas locales provienen del cliente de Django en memoria. Las públicas se visitan sin autenticación y con peticiones limitadas a GET del sitio. Se comprueba respuesta, errores de JavaScript, desbordamiento, aviso de cookies, suma de opciones en TI-RADS e imagen y botón de O-RADS. No se compara píxel a píxel ni se validan criterios médicos. La versión pública conserva el menú previo a Física RM.

**Incidencias previas a la actualización, reproducidas solo en local y pendientes de corrección**

- Una categoría sin imagen provoca `ValueError` al acceder a `imagen1.url` en [la plantilla de resultados](cuestionario/templates/resultadosbusqueda.html). Se reprodujo creando un caso sin imagen y buscando su título.
- La [vista INCIDENTALOMA](algoritmos/views.py) devuelve `None` y falla en su URL directa. No se encontró un enlace en las plantillas versionadas.
- [El buscador](cuestionario/views.py) pagina sin ordenar. Aunque las cantidades por página pasaron la prueba, Django advierte de que la distribución de los registros puede variar.

**Repetición desde PowerShell** con el entorno local, Chrome, Node y Playwright Core ya disponibles. Si se usa otra instalación, definir `PLAYWRIGHT_CORE` con su ruta absoluta. La segunda orden consulta la web pública. Para repetir PostgreSQL iniciar Docker Desktop y aplicar la preparación de `PYTHONPATH` de 7.2.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.referencia_web
node scripts/referencia_web.cjs --publica
.\.venv\Scripts\python.exe -B -m scripts.verificar_postgresql --version-pg 18.6
```

#### Réplica aislada y copia de archivos 7.5

**Copia puntual.** El 9 de diciembre de 2026 se ejecutó [copiar_web_vm.py](scripts/copiar_web_vm.py) por SSH sin escribir en el servidor. La carpeta hermana de `webpage`, `Copia-VM-2026-12-09`, contiene el ZIP, su huella, el resumen y las instrucciones. No forma parte de Git. Se recuperaron los 4.190 archivos a un directorio temporal de Linux y se verificó cada SHA-256. El ZIP de 2.863.522.473 bytes tuvo la misma huella en Windows y Linux. Cuatro pares de nombres de `Media/` se distinguen solo por mayúsculas y minúsculas. Restaurar en un sistema de archivos sensible a esa diferencia.

La copia contiene 1.361 archivos de medios, 2.622 estáticos y 207 de código, plantillas y otros recursos. Quedan fuera PostgreSQL, secretos en archivos dedicados, archivos ocultos, el entorno instalado y la configuración del sistema. El código histórico contiene una credencial incrustada del portal. Mantener el ZIP privado y fuera de repositorios. No está cifrado. Revisar la rotación de esa credencial por separado. Quedan pendientes el respaldo de configuración, la protección del disco y la recuperación conjunta con una base del mismo periodo.

**Réplica reproducible.** Iniciar Docker Desktop en modo Linux. Desde `webpage`, ejecutar lo siguiente en PowerShell con el ZIP de diseño original en la carpeta superior.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.replicar_vm
```

[El lanzador](scripts/replicar_vm.py) obtiene la revisión histórica `c269782` de Git y combina su código con las plantillas y los recursos de diseño v1. Mantiene las tres plantillas de inicio y búsqueda posteriores al ZIP, que coinciden con la VM. Conserva la integración segura de GitHub para el portal y sustituye los servicios externos por respuestas de prueba. No ejecuta archivos de la copia privada. El inventario comparado con la VM dio 34 de 34 plantillas y 169 de 171 archivos Python coincidentes tras normalizar saltos de línea. Los distintos son las pruebas de cuestionario y la vista que consulta el portal. El código de Física RM se incorpora en una fase posterior.

| Componente | Responsabilidad |
|---|---|
| [Dockerfile](scripts/replica/Dockerfile), [.dockerignore](scripts/replica/.dockerignore) y [dependencias](scripts/replica/requirements.txt) | Construir una imagen Linux de ensayo con Python 3.8.10 y las versiones utilizadas por la web. Se excluyen tareas ajenas a la aplicación. Se utiliza un único adaptador de PostgreSQL. |
| [Compose](scripts/replica/compose.yaml) y [Nginx](scripts/replica/nginx.conf) | Red interna, sin puertos publicados. Nginx comparte únicamente los recursos públicos. PostgreSQL 18.6 usa memoria temporal. |
| [Ajustes](scripts/replica/ajustes_ensayo.py) y [arranque](scripts/replica/iniciar.py) | Validar la conexión, migrar la base desechable, recoger estáticos, generar una imagen sintética e iniciar Gunicorn 20.1.0 con Django 4.2.11. |
| [Recorrido HTTP](scripts/replica/comprobar.py) y [pruebas](scripts/replica/pruebas_vm.py) | Comprobar ocho páginas, cinco respuestas 404 y tres recursos públicos. Heredar las comprobaciones de 7.4 y distinguir el fallo histórico por falta de imagen. |

**Resultados.** Pasaron las 16 comprobaciones HTTP. En Django pasaron 15 pruebas y una quedó marcada como omitida tras reproducir el `ValueError` de la plantilla histórica de Pensamiento cuando falta la imagen. Se conserva esa incidencia para contrastarla durante la actualización. Las dos pruebas de búsqueda que fallaban con las plantillas antiguas del ZIP pasaron al usar las versiones observadas en la VM. La rama de desarrollo mantuvo 82 pruebas Django y 52 de cálculo correctas. Sigue la advertencia de paginación sin orden. No se modificaron servicios de Azure. El entorno de ensayo se retira al terminar.

#### Comparación de Python 7.6

El [lanzador](scripts/replicar_vm.py) reconstruye una sola vez el código histórico de 7.5. Cada variante usa su propia red, base y volumen temporal. Se conserva Django 4.2.11 para separar este ensayo de la actualización de Django. Las imágenes Linux también cambian de Debian Buster a Bookworm. No se puede atribuir una diferencia únicamente al intérprete.

Se mantienen 48 versiones comunes en las [dependencias de ensayo](scripts/replica/requirements.txt). La instalación sin ajustes falló al preparar el adaptador antiguo de PostgreSQL en 3.12. La selección por intérprete conserva intacta la referencia histórica.

| Paquete | Python 3.8.10 | Python 3.12.16 | Motivo |
|---|---|---|---|
| psycopg2-binary | 2.9.3 | 2.9.11 | Adaptador compilado para el intérprete nuevo |
| Pillow | 9.0.1 | 12.3.0 | Soporte binario para imágenes |
| MarkupSafe | 2.1.2 | 2.1.5 | Versión con binario para 3.12 |
| setuptools | 60.9.3 | 80.9.0 | Mantener temporalmente `pkg_resources` para los paquetes históricos |
| backports.zoneinfo | 0.2.1 | Se omite | 3.12 incluye `zoneinfo` |

Para repetir la comparación se requieren Docker Desktop en modo Linux, el ZIP de diseño de 7.5 y las herramientas de navegador de 7.4. Ejecutar desde `webpage` en PowerShell.

```powershell
# Sin argumentos se mantiene la réplica de 3.8. Para ejecutar solo la nueva, usar --python 3.12.
.\.venv\Scripts\python.exe -B -m scripts.replicar_vm --comparar
```

El [verificador HTTP](scripts/replica/comprobar.py) registra estado, tipo y SHA-256 de cada respuesta. Solo se normaliza el valor aleatorio del campo CSRF. El [navegador](scripts/referencia_web.cjs) reproduce el HTML recibido con estáticos históricos y la imagen sintética, sin conectar con producción. En `.local/comparacion76-…` se guardan las dos galerías y `comparacion.json`. Una diferencia de respuestas, capturas, número de pruebas u omisiones detiene el ensayo.

En la primera ejecución las 16 respuestas coincidieron y tres capturas de portada diferían en las zonas del GIF y del reproductor. Una espera fija y la precarga del vídeo por sí solas no estabilizaron los controles. Solo en el navegador de ensayo se muestra el primer fotograma del GIF y se precarga el vídeo local hasta que emite `loadeddata`. Se comprueba que tiene controles y permanece pausado en el segundo cero. Para la captura se representa el fotograma decodificado en un lienzo con los estilos calculados del vídeo. Se compara el PNG completo. Quedan fuera el aspecto de los controles nativos, la reproducción completa y el tiempo de carga de la web real.

La réplica mantiene los límites de 7.5. No incluye las tareas programadas de la VM, las integraciones externas reales ni Física RM. La paginación sin orden y el uso de `pkg_resources` por Dash quedan registrados para revisión. No usar la imagen de ensayo para desplegar.

**Resultado del 9 de diciembre.** Coincidieron las 16 respuestas HTTP y los 18 pares de capturas a 390 y 1.440 px, incluidos los avisos de cookies. Pasaron 15 pruebas Django en cada variante. En ambas se marcó como omitida la misma prueba al reproducir el fallo histórico de Pensamiento sin imagen. Chrome completó las 16 comprobaciones por variante sin incidencias. No se detectaron regresiones nuevas en el alcance ensayado.

#### Comparación de Django 7.7

El 9 de diciembre se seleccionó [Django 5.2.20](https://www.djangoproject.com/download/), último parche de la serie 5.2 LTS en esa fecha. Las dos imágenes parten de la misma versión de Python 3.12.16 sobre Bookworm. Se comparten las [dependencias comunes](scripts/replica/requirements-base.txt). Al comparar los 52 paquetes enumerados por `pip freeze`, solo difieren Django y asgiref, que pasa de 3.6.0 al mínimo 3.8.1 exigido por [Django 5.2.20](https://pypi.org/project/Django/5.2.20/).

Con los requisitos de 7.6, desde PowerShell en `webpage`, ejecutar el [lanzador](scripts/replicar_vm.py).

```powershell
# Ambas versiones reciben la misma copia del código y bases sintéticas independientes.
.\.venv\Scripts\python.exe -B -m scripts.replicar_vm --comparar-django
```

Revisar `comparacion.json` y los dos archivos `index.html` de `.local/comparacion77-…`. El ensayo conserva las reglas visuales y la normalización de CSRF de 7.6. También compara la versión completa de Python y ejecuta `makemigrations --dry-run --check --noinput` en la variante 5.2. Para repetir la comparación entre intérpretes se conserva `--comparar`.

**Transición puntual de PostgreSQL 18.6.** En otra red temporal se ejecutaron dos contenedores sucesivos sobre una misma base desechable. Django 4.2.11 aplicó 104 migraciones y guardó una entrada sintética. Django 5.2.20 encontró cero migraciones pendientes y recuperó el mismo identificador, título, HTML con acentos y ruta de imagen. Esta prueba adicional se ejecutó por separado. No comprueba archivos reales ni garantiza el estado del esquema de Azure.

**Resultado.** En ambas versiones pasaron 15 pruebas Django y se reprodujo el fallo histórico de Pensamiento sin imagen, registrado como omisión. Las 16 respuestas HTTP coincidieron. En la primera comparación variaron seis píxeles bajo el aviso de cookies de móvil. Al repetir con `--disable-gpu` en Chrome solo para las réplicas coincidieron los 18 pares de PNG sin tolerancias. La prueba de modelos no detectó migraciones por generar. La réplica 3.8.10 también superó las 16 verificaciones HTTP y mantuvo la misma omisión.

Se conservan los límites de 7.6, incluidas las advertencias de paginación y `pkg_resources`. Quedan pendientes la incorporación de Física RM a la réplica, el editor, las integraciones reales y el ensayo de recuperación antes de plantear un despliegue.

#### Integración y verificación de Física RM 7.8.1 y 7.8.2

Ejecutar en PowerShell desde `webpage`, en la rama `FISICA_RM`, con los requisitos de 7.7, la SQLite editorial local y `MediaPrivada`. Iniciar Docker Desktop en modo Linux. Este ensayo espera la biblioteca completa en borrador.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.replicar_vm --fisica
```

1. El [lanzador](scripts/replicar_vm.py) extrae el código confirmado en `HEAD` y combina el diseño v1 con la navegación y la hoja de estilos de la rama bajo los nombres usados en la VM. Las demás modalidades conservan la revisión histórica. La [configuración adicional](scripts/replica/fisica.yaml) monta los medios privados y la carpeta de transferencia en memoria solo dentro de Django. Los [ajustes de ensayo](scripts/replica/ajustes_ensayo.py) habilitan la edición local exclusivamente en esta variante.
2. El [proceso local](scripts/integrar_fisica.py) abre SQLite en modo lectura, trabaja sobre una copia en memoria y exporta los capítulos a un ZIP temporal. Comprueba las huellas de la base original y de sus medios al finalizar. El ZIP viaja por entrada estándar a Docker. No se monta el directorio editorial en el contenedor.
3. El [verificador interno](scripts/replica/comprobar_fisica.py) valida el destino y el paquete, simula la operación, importa, comprueba el respaldo y repite la aplicación. Contrasta los archivos, las tablas externas y el ZIP reexportado. Las vistas obtenidas con OTP temporal se cotejan con los artículos y figuras de origen. Se comprueba también el acceso anónimo mediante Nginx.
4. [Chrome](scripts/lectura_fisica.cjs) recibe por memoria las vistas previas autenticadas y las figuras. A 390 y 1.440 px decodifica cada imagen, mide el contenido MathML y modifica un control por panel. Comprueba la respuesta del panel y el desbordamiento de la página. El [recorrido HTTP](scripts/replica/comprobar.py) incluye las portadas públicas de Física RM y del laboratorio.

Abrir `web/index.html` e `informe.json` dentro de la carpeta `.local/fisica78-…` indicada al terminar. La galería solo incluye páginas públicas de la réplica. Es correcto que los borradores no aparezcan allí. Los contenedores y sus volúmenes se retiran al terminar.

**Límites.** La comprobación de OTP usa el cliente de Django. Chrome reproduce las respuestas de esa sesión sin credenciales ni acceso directo al servidor. Medir MathML y mover un control no equivale a revisar científicamente cada expresión ni a probar todos los parámetros. No se han cambiado la licencia, el editor de producción, los servicios externos ni Azure. La recuperación conjunta queda para 7.9.

**Resultado del 9 de diciembre.** Se validaron 16 capítulos, 1.088 bloques, 89 figuras y 34 fichas. Coincidieron 1.138 huellas, la reexportación y las vistas con OTP. No cambiaron las 69 tablas ajenas durante la importación. Nginx sirvió los 80 estáticos y devolvió 404 en las 142 rutas privadas probadas sin autenticar. A cada ancho se midieron 418 elementos MathML y se probaron 35 paneles. Pasaron 17 comprobaciones HTTP generales y 20 de navegador público. En Django pasaron 82 pruebas y se reprodujo la omisión conocida de Pensamiento sin imagen.

#### Auditoría del editor 7.8.3

El 9 de diciembre de 2026 se inspeccionaron los modelos registrados en Django, los formularios de alta de Admin con permisos de superusuario y las migraciones versionadas. Se utilizó `Webb.settings_test` y una copia de SQLite en memoria abierta desde el original en modo de solo lectura. La huella SHA-256 del archivo original no cambió. No se consultaron los artículos de producción.

| Aplicación | Modelos con RichTextField | Campos | Modelos registrados en Admin | Editores en formularios de alta | Migraciones con ckeditor.fields |
|---|---:|---:|---:|---:|---:|
| AVANCE | 8 | 15 | 8 | 15 | 1 |
| MAS | 3 | 18 | 3 | 18 | 3 |
| RM | 8 | 36 | 7 | 34 | 1 |
| TC | 8 | 36 | 7 | 34 | 4 |
| blog | 6 | 40 | 6 | 40 | 20 |
| cuestionario | 2 | 2 | 2 | 2 | 2 |
| medicina | 2 | 4 | 2 | 4 | 3 |
| placa | 5 | 18 | 5 | 18 | 6 |
| **Total** | **42** | **169** | **40** | **165** | **40** |

El paquete local `django-ckeditor==6.2.0` incorpora CKEditor 4.17.1. El [mantenedor de la integración](https://pypi.org/project/django-ckeditor/) desaconseja su uso. Retirar ahora el paquete rompería las importaciones de modelos y migraciones históricas. Antes de retirarlo hay que probar tanto una instalación limpia como la actualización de una copia existente. Conservar las migraciones aprobadas.

Solo TC, blog y cuestionario aportaron datos históricos en esta SQLite. En 91 registros se encontraron 303 valores HTML no vacíos, 49 etiquetas de imagen, 198 enlaces, tres tablas y 4.723 atributos de estilo. Son apariciones, no archivos únicos. Harán falta muestras representativas de las otras cinco aplicaciones. La [guía de migración](https://ckeditor.com/docs/ckeditor5/latest/updating/ckeditor4/migration-from-ckeditor-4.html) advierte de pérdidas si el nuevo editor no reconoce el formato de entrada.

**Física RM.** El [formulario](FISICARM/forms.py) elige el widget sin requerir un cambio de columna. De 1.088 bloques, 902 utilizan el widget local (814 textos, 56 epígrafes y 32 tablas). Las 50 ecuaciones tienen área MathML propia. Las 89 imágenes, 35 relaciones con experimentos y 12 separadores siguen flujos independientes. Al desactivar la opción local se edita el código en un área de texto. El [JavaScript de tablas](static/fisicarm/js/editor.js) depende de la API de CKEditor 4 y requiere una adaptación específica.

**Pruebas del servidor.** Se construyó un `BloqueForm` por bloque y se pasó el valor inicial a `clean_contenido` cuando existía ese campo. Los 952 resultados coincidieron exactamente con el original. Se restauraron 368 expresiones insertadas en 146 bloques y el validador rechazó eliminar el primer marcador de cada uno. Las 32 tablas originales pasaron. Al envolverlas en `<figure class="table">…</figure>`, formato [documentado por CKEditor 5](https://ckeditor.com/docs/ckeditor5/latest/features/tables/tables.html), las 32 fallaron. El [validador](FISICARM/lectura.py) exige una tabla directa. Se simuló el formato HTML sin cargar el editor nuevo.

**Opciones consultadas el 9 de diciembre de 2026**

| Opción | Coste de licencia y condiciones | Implicación para el proyecto |
|---|---|---|
| [CKEditor 5 por CDN](https://ckeditor.com/pricing/) | Plan comercial Free de 0 USD al mes, 1.000 inicializaciones mensuales y 60 USD por bloque adicional de 1.000 según tarifa | Requiere clave, conexión externa y control de consumo. [Cada instancia cuenta](https://ckeditor.com/docs/ckeditor5/latest/getting-started/licensing/usage-based-billing.html). Con ocho editores por formulario, 125 aperturas completas agotarían el cupo si todos se inicializan. |
| [CKEditor 5 autoalojado GPL 2+](https://ckeditor.com/legal/ckeditor-licensing-options/) | Sin canon para las funciones abiertas si se cumplen las condiciones de la GPL | Permite servir los recursos localmente. No se encontró una licencia de proyecto que permita confirmar la compatibilidad. Verificarla antes de elegir esta opción. |
| [CKEditor 5 autoalojado comercial](https://ckeditor.com/docs/ckeditor5/latest/getting-started/licensing/license-key-and-activation.html) | Presupuesto personalizado | Mantiene los recursos en el servidor propio. Confirmar las condiciones de activación y las comunicaciones externas de la oferta. |
| [CKEditor 4 LTS](https://ckeditor.com/docs/ckeditor4/latest/support/licensing/extended-support-model.html) | Presupuesto comercial, soporte extendido hasta diciembre de 2029 | Puente temporal para los formularios históricos. La instalación actual no incluye ese soporte. |
| [Tiptap de código abierto](https://tiptap.dev/docs/editor/getting-started/overview) | Núcleo MIT sin canon, extensiones avanzadas aparte | Alternativa autoalojada si se descartan el CDN y el coste comercial. Exige integrar la barra y comprobar su conversión de HTML. |

**Decisión del autor.** Comenzar con [Tiptap abierto](https://github.com/ueberdosis/tiptap/blob/main/LICENSE.md) autoalojado en Física RM. Conservar código privado, posibilidad de monetización y avisos de licencia. Mantener intactas las entradas de las ocho aplicaciones históricas. Una futura conversión se revisará artículo a artículo, con respaldo y vista previa antes de confirmar.

Antes de desplegar, abrir, editar, guardar y reabrir en navegador tablas, listas, epígrafes, referencias y fórmulas. Adaptar únicamente las estructuras reconocidas de tablas, preservar los marcadores y mantener la validación del servidor. Comparar enlaces, estilos, imágenes y contenido con el original. Probar OTP y permisos, la vuelta al formulario anterior, las migraciones y la lectura pública.

#### Piloto local de Tiptap en Física RM

El [formulario](FISICARM/forms.py) carga Tiptap solo para contenido visual válido y cuando `FISICARM_TIPTAP_LOCAL` está activo. Se habilita en [desarrollo](Webb/settings_local.py) y en la [réplica integrada](scripts/replica/ajustes_ensayo.py). Sin JavaScript o con la opción desactivada queda el área de texto. Para volver a ella, desactivar esa opción y reiniciar Django. No cambiar las migraciones, las columnas ni los editores de las otras aplicaciones.

Se eligió la [integración directa](frontend/fisicarm/editor.js) para controlar las tablas y los marcadores de MathML con el esquema existente. La barra admite formato, índices, listas, enlaces HTTP y HTTPS, niveles H2 a H4, filas y columnas, deshacer y rehacer. El pegado conserva el texto plano. El editor compara texto, intervalos con formato, enlaces y estructura antes de ocultar el código. Si el documento queda igual al inicial, envía el HTML original. Si cambia, se valida la nueva serialización en Django. Los marcadores como `[[F1]]` se restituyen en el servidor.

Las versiones se fijan en [package.json](frontend/fisicarm/package.json) y [package-lock.json](frontend/fisicarm/package-lock.json). El [compilador](frontend/fisicarm/compilar.mjs) agrupa Tiptap 3.35.2 y sus extensiones con esbuild. Distribuir juntos `tiptap.min.js`, [estilos](static/fisicarm/editor/tiptap.css) y [licencias](static/fisicarm/editor/LICENCIAS.txt). El navegador no necesita un CDN. Node solo es necesario para recompilar y ejecutar las comprobaciones de navegador.

```powershell
# Desde webpage, solo al reconstruir el editor.
npm --prefix frontend/fisicarm ci --ignore-scripts
npm --prefix frontend/fisicarm run build
npm --prefix frontend/fisicarm audit

# Comprobar el editor distribuido con la SQLite y las herramientas de navegador de 7.4.
.\.venv\Scripts\python.exe -B -m scripts.verificar_editor
```

El [ensayo de Django](scripts/verificar_editor.py) abre SQLite en modo lectura y copia los registros en memoria. [Chrome](scripts/verificar_editor.cjs) recibe formularios de una sesión OTP temporal y devuelve sus valores al cliente de Django. Se conservan capturas de los ejemplos sintéticos en `.local/editor-rm-…`. No se graban vistas privadas de los capítulos. Para revisar a mano, reiniciar el lanzador local, abrir «Leer capítulo» → «Editar bloques» → «Editar o mover» y comprobar la barra. Usar «Cancelar» para salir sin guardar. Probar altas en un borrador de ensayo.

**Resultados del 9 de diciembre.** Los 902 bloques visuales conservaron su HTML al abrirlos sin cambios y aceptaron una inserción simulada con validación de servidor. Ninguno necesitó el modo de respaldo. Se guardaron y reabrieron tres altas y cuatro ediciones sintéticas con OTP. El hash de SQLite permaneció idéntico. En desarrollo pasaron 82 pruebas Django y 52 de cálculo. La réplica temporal se probó con los cambios locales superpuestos al commit 23, antes del ajuste final de estilos y del texto de ayuda. Pasaron 82 pruebas y se reprodujo la omisión de Pensamiento sin imagen. Coincidieron 83 estáticos y 1.138 huellas. Las 142 rutas privadas devolvieron 404. El lanzador habitual `--fisica` usa el código y los ajustes de edición de la revisión confirmada.

#### Piloto local de Física de TC 7.8.3.5.1 a 7.8.3.5.3

El commit 25 `1367af6` está en GitHub. El piloto fue aprobado en el commit 26. [La migración 0013](TC/migrations/0013_origen_editor_fisica.py) añade el origen por entrada. Se aplicó únicamente en la SQLite local tras comprobar una copia privada en `.local/antes-tc-0013-20261209-161135.sqlite3`. Las cinco filas conservaron sus 22 columnas anteriores y las nueve huellas SHA-256 de los textos. Se compararon las fechas con el mismo lector SQLite para evitar diferencias entre cadenas y objetos datetime.

[El administrador](TC/admin.py) usa [el formulario](TC/forms.py) con `TC_TIPTAP_LOCAL` activo en desarrollo y pruebas. Al dar de alta asigna el origen en el servidor. Los campos de contenido usan [el editor compartido](frontend/fisicarm/editor.js) con H4 bajo los títulos H3, listas, enlaces HTTP(S) y tablas sencillas. Los archivos siguen separados. El servidor valida y reconstruye el HTML antes de guardarlo. Si un texto tiene contenido, la plantilla necesita su título para mostrarlo. Las entradas antiguas o de origen desconocido se consultan como texto simple y solo se guardan los metadatos modificados. Los archivos, la fecha de publicación y ambos textos quedan fuera de ese formulario.

**Comprobación manual.** Reiniciar el lanzador local porque usa `--noreload`. Entrar con OTP, abrir TC → Entradas físicas y comprobar la columna Origen. Abrir una histórica y salir sin guardar. En Añadir, escribir en los dos campos, deshacer solo en el segundo y probar una tabla. Cancelar para no crear una entrada. Si se guarda una prueba, usar datos sintéticos y reabrirla. La vista local permite consultar las altas por su URL sin un paso de publicación.

**Verificación reproducible desde webpage**

```powershell
npm.cmd --prefix frontend/fisicarm run build
.\.venv\Scripts\python.exe -B manage.py check --settings=Webb.settings_test
.\.venv\Scripts\python.exe -B manage.py makemigrations --dry-run --check --settings=Webb.settings_test
.\.venv\Scripts\python.exe -B manage.py test --settings=Webb.settings_test --noinput
.\.venv\Scripts\python.exe -B -m scripts.verificar_editor
.\.venv\Scripts\python.exe -B -m scripts.auditar_historicos
# Con Docker Desktop local y el PYTHONPATH temporal de 7.2
.\.venv\Scripts\python.exe -B -m scripts.verificar_postgresql --version-pg 18.6
```

Pasaron 87 pruebas en cada motor. [Las pruebas de TC](TC/tests.py) incluyen OTP, permisos, HTML rechazado, POST manipulado y lectura pública. [El ensayo de conservación](scripts/verificar_tc.py) trabaja en memoria. [Chrome](scripts/verificar_editor.cjs) comprobó 390 y 1440 px, deshacer y rehacer, tabla y encabezado. [Django](scripts/verificar_editor.py) validó alta y reapertura y 902 bloques de RM. La auditoría inició ocho editores. Se ensayó la vuelta a 0012 y la reaplicación en copias desechables de SQLite y PostgreSQL 18.6. Una reversión elimina la procedencia de las altas nuevas, por lo que hay que respaldarla antes de retroceder. La copia de SQLite no contiene los archivos multimedia. Sin conversión de históricos, retirada de CKEditor, despliegue ni cambios en Azure.

#### Conversión voluntaria de Física TC 7.8.3.5.4

El commit 26 `75b361c` está en GitHub. El autor aprobó el bloque en el commit 27. La migración [0014](TC/migrations/0014_respaldo_fisica_tc.py) crea una tabla privada sin registro en Admin. Se aplicó solo en SQLite local tras verificar `.local/antes-tc-0014-20261209-163924.sqlite3`. Coinciden las huellas de las cinco entradas con todos sus campos y cuatro archivos antes y después. Permanecen históricas, con cero operaciones de conversión guardadas.

**Revisión manual.** Reiniciar el lanzador local. Con OTP y permiso de cambio, abrir TC → Entradas físicas → una histórica. Guardar primero cualquier modificación del formulario. Elegir «Revisar conversión a Tiptap». Comparar ambas secciones, los avisos, las rutas, los tamaños, las huellas y los enlaces. Las columnas se apilan en móvil. Volver sin confirmar conserva el original. Solo al marcar la casilla y enviar se modifican los textos, que pasan a la lectura local de inmediato. En una entrada convertida aparece «Revisar restauración del original». No se ofrece esa acción en altas nativas de Tiptap.

**Recorrido del código**

1. [El administrador](TC/admin.py) comprueba el piloto local, la sesión OTP y el permiso. [El formulario](templates/admin/tc/fisicatc/edicion.html) añade la revisión y una huella para detectar formularios abiertos antes de un cambio.
2. [La preparación](TC/conversion.py) examina ambos textos. Solo reconstruye formatos conocidos. Retira estilos compatibles con la vista previa pero ausentes del editor, convierte H3 en H4 y omite un espacio oculto vacío. Rechaza formatos desconocidos, contenido activo y archivos ausentes. [La comparación](templates/admin/tc/fisicatc/comparar.html) muestra una vista del formato sin cargar los destinos externos. No reproduce toda la página pública.
3. En el POST se vuelve a calcular el plan y se valida la firma ligada al usuario, la entrada y la versión durante 30 minutos. Se comprueba la confirmación y se guarda en una transacción la copia, los dos textos, el origen, la fecha de edición y el registro de Admin. PostgreSQL bloquea la fila. SQLite utiliza su propio bloqueo de escritura.
4. [RespaldoFisicaTC](TC/models.py) conserva los campos y sus huellas, los archivos codificados en base64 y una huella conjunta. Límite local de 16 MiB de archivos por entrada para acotar memoria y crecimiento por copia. No hay purga automática. Las copias comparten la base y no sustituyen un respaldo externo. Si se elimina la entrada se conserva la copia desvinculada.
5. Restaurar recupera el HTML exacto y el origen histórico. Conserva los metadatos actuales y exige que los archivos sigan coincidiendo. La versión Tiptap reemplazada queda respaldada, sin botón para reaplicarla. No revertir la migración 0014 con copias útiles porque se eliminaría su tabla.

**Pruebas del 9 de diciembre.** Repetir los comandos de comprobación, pruebas, navegador y PostgreSQL del piloto anterior con el controlador local de 7.2. Pasaron 94 pruebas por motor. [Los casos de conversión](TC/test_conversion.py) comprueban permisos, confirmación, firma, cambios concurrentes, respaldo manipulado, recursos, nulos y reversión ante un fallo simulado. [El verificador](scripts/verificar_tc.py) convirtió y restauró las cinco entradas dentro de una copia en memoria. Coincidieron nueve huellas y se conservaron 15 enlaces. Chrome editó las nueve propuestas, comprobó la comparación sintética a 390 y 1440 px y se validaron 902 bloques de RM. Sin despliegue, conversión masiva ni extensión a otras aplicaciones.

#### Extensión local y ensayo sin CKEditor 7.8.3.5.5.1 a 7.8.3.6

El commit 28 `d64b137` está en GitHub. Este bloque del 9 de diciembre de 2026 queda pendiente de revisión antes del commit 29. Se detiene antes de 7.9.

**Formularios.** [EntradaConOrigen](Webb/origen.py) declara una columna no editable. [EntradaAdmin](Webb/edicion.py) elige Tiptap en las altas y en las reaperturas con procedencia conocida. En las entradas históricas y de origen desconocido solo admite metadatos de una lista explícita y guarda únicamente los modificados y la fecha de edición, cuando existe. Los archivos y las relaciones no entran en ese formulario. Física TC conserva su tratamiento específico. Las novedades de TC y RM siguen sin registrar en Admin. [La configuración local](Webb/settings_local.py) activa las ocho aplicaciones. No se han alterado los ajustes de producción.

Se modificaron models.py y admin.py de TC, blog, cuestionario, RM, placa, medicina, MAS y AVANCE. Las ocho migraciones de origen añaden la columna a 39 modelos. Física TC ya la tenía. Se aplicaron exclusivamente esas migraciones en SQLite local tras comprobar `.local/antes-editores-20261209-165751.sqlite3`. Coincidieron los valores previos de 1.525 filas en 72 tablas de datos. Se comprobaron integridad y claves externas. Las 91 entradas siguen marcadas como históricas. Queda pendiente en SQLite la migración previa `FISICARM.0009_base_transferencia`, fuera de esta intervención. Una reversión de las columnas de procedencia requiere conservar antes las marcas de las altas nuevas.

**Formatos y respaldos.** [El editor de artículos](frontend/fisicarm/editor.js) añade color, tamaño y sangría. [El formulario](TC/forms.py) limita los estilos permitidos, sin ampliar el perfil de bloques de Física RM. [La conversión](TC/conversion.py) admite también cursiva y negrita de etiquetas antiguas. Los estilos descartados se avisan y los no reconocidos impiden la conversión. [El respaldo](Webb/respaldos.py) descubre todos los campos de archivo y guarda las claves de las relaciones. Los primeros 16 MiB disponibles se usan para archivos completos en la instantánea. Los que no caben se copian por bloques bajo `.local/respaldos-articulos` con SHA-256. La revisión no escribe archivos. Hay que respaldar también esa carpeta cuando contenga datos. Tras un fallo de la transacción puede quedar una copia íntegra reutilizable. No hay purga automática.

**Resultados comparables.** El informe original corresponde al commit 28. El [verificador actualizado](scripts/evaluar_editores.py) ya utiliza los formularios activos y genera `.local/compatibilidad-tiptap-actual.html`. La prueba incluye un POST manipulado por histórico, una copia temporal de recursos para los candidatos y la recuperación exacta de los campos en memoria.

| Prueba | Antes | Ahora |
|---|---:|---:|
| Campos con edición visual tras adaptar | 192 de 303 | 212 de 303 |
| Entradas con todos sus textos compatibles | 32 de 91 | 41 de 91 |
| Entradas que también pasan recursos y vínculos | 29 de 91 | 41 de 91 |
| Candidatas en TC / blog / cuestionario con recursos | 14 / 11 / 4 | 22 / 15 / 4 |

Los 40 formularios y sus 165 editores pasaron alta y reapertura con datos sintéticos. Se conservaron los 91 históricos ante envíos manipulados. El cambio de criterios de respaldo explica parte de la mejora. En 15 artículos hay imágenes incrustadas. Solo Física TC ofrece conversión voluntaria en Admin. Se mantienen pendientes muestras históricas representativas de las otras cinco aplicaciones que carecen de artículos en local. Ninguna conversión de ensayo se conservó. El navegador comprobó la barra de artículos a 390 y 1440 px, la edición de las nueve propuestas de Física TC y 902 bloques de Física RM.

**Retirada en réplica.** [El ensayo](scripts/ensayar_sin_ckeditor.py) parte de la imagen de Django 5.2 de 7.8, de la revisión confirmada y de los archivos explícitos en revisión. Usa las plantillas v1, red interna y PostgreSQL desechable. [La imagen derivada](scripts/replica/Dockerfile.sin-editor) desinstala django-ckeditor y django-js-asset. [El adaptador](scripts/replica/campo_historico.py) conserva la ruta de importación de RichTextField mediante TextField sin widget. Solo se instala en la copia de Docker. No se reescribieron migraciones antiguas. Se verificaron migraciones desde cero, ausencia de cambios de esquema pendientes y ausencia de paquetes y estáticos de CKEditor. Django 5.2.20 con PostgreSQL 18.6 ejecutó 99 pruebas, 98 correctas y la omisión conocida de Pensamiento sin imagen en el diseño v1. El contenedor y los volúmenes del ensayo se retiraron. El entorno de trabajo sigue teniendo las dependencias originales. No se debe desinstalar CKEditor allí sin resolver primero la compatibilidad de las importaciones y la configuración.

**Comprobación manual.** Reiniciar el lanzador local. Con OTP abrir Añadir en TC abdomen y en el blog. Escribir textos distintos y aplicar color, tamaño y sangría. Cancelar para no publicar una prueba local. En una histórica comprobar la consulta sin editor y salir sin guardar. Solo en Física TC se ofrece comparar la conversión. Revisar el informe filtrando por aplicación.

**Repetición desde webpage** con Docker Desktop, la imagen de 7.8 y las herramientas de navegador de 7.4. Las 98 pruebas ordinarias pasaron en SQLite y en PostgreSQL 18.6. El ensayo de transferencia confirmó 1.138 huellas, 83 estáticos, 34 módulos y 70 tablas externas intactas.

```powershell
npm.cmd --prefix frontend/fisicarm run build
.\.venv\Scripts\python.exe -B manage.py check --settings=Webb.settings_local
.\.venv\Scripts\python.exe -B manage.py makemigrations --dry-run --check --settings=Webb.settings_test
.\.venv\Scripts\python.exe -B manage.py test --settings=Webb.settings_test --noinput
.\.venv\Scripts\python.exe -B -m scripts.verificar_editor
.\.venv\Scripts\python.exe -B -m scripts.evaluar_editores
.\.venv\Scripts\python.exe -B -m scripts.ensayar_sin_ckeditor
# Con el PYTHONPATH temporal indicado en 7.2
.\.venv\Scripts\python.exe -B -m scripts.verificar_postgresql --version-pg 18.6
```

#### Evaluación de la extensión por modelo 7.8.3.5.5

El commit 27 `bf2c548` está en GitHub. Este ensayo inicial del commit 28 evaluó el perfil de Física TC sin activar editores adicionales, cambiar esquemas ni convertir artículos reales. Las cifras del 9 de diciembre solo representan los registros disponibles en la SQLite local. Los artículos de RM de la tabla pertenecen a la aplicación histórica RM, independiente de FISICARM.

| Aplicación | Modelos | Formularios probados | Campos de alta | Textos editables / con contenido | Entradas con todos los textos / total | También pasan recursos y relaciones |
|---|---:|---:|---:|---:|---:|---:|
| TC | 8 | 7 | 34 | 121/204 | 17/58 | 14 |
| blog | 6 | 6 | 40 | 67/95 | 11/29 | 11 |
| cuestionario | 2 | 2 | 2 | 4/4 | 4/4 | 4 |
| placa | 5 | 5 | 18 | Sin muestras | — | — |
| RM | 8 | 7 | 34 | Sin muestras | — | — |
| MAS | 3 | 3 | 18 | Sin muestras | — | — |
| medicina | 2 | 2 | 4 | Sin muestras | — | — |
| AVANCE | 8 | 8 | 15 | Sin muestras | — | — |
| Total | 42 | 40 | 165 | 192/303 | 32/91 | 29 |

**Repetición desde webpage** con Chrome, Node y las herramientas de 7.4. Cerrar cualquier edición local para poder comprobar la huella de SQLite.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.evaluar_editores
Start-Process .\.local\compatibilidad-tiptap-actual.html
.\.venv\Scripts\python.exe -B manage.py test --settings=Webb.settings_test --noinput
```

[El ensayo Django](scripts/evaluar_editores.py) lee SQLite en modo de solo lectura y trabaja sobre su copia en memoria. Una sesión OTP temporal recorre las altas de Admin. El prototipo sustituye los campos enriquecidos únicamente durante cada prueba. [Chrome](scripts/evaluar_editores.cjs) recibe los campos sin datos de sesión, escribe un valor distinto en cada uno y devuelve los valores sintéticos. Django guarda, reabre y revierte cada alta. Los 165 campos pasaron. Los cuatro campos restantes pertenecen a TC.novedadestc y RM.novedadesrm, sin formulario registrado. Se verificaron las huellas de las tablas ajenas a Física RM en la copia y la del archivo SQLite de origen.

Para cada artículo se intenta adaptar cada texto con el conversor del piloto. Se comparan el texto con espacios normalizados y los destinos de los enlaces. Chrome comprueba la apertura visual, la edición y deshacer sin red. Si pasan todos sus textos se ensaya su escritura y recuperación exacta en memoria. No se asigna procedencia ni se crea un respaldo persistente. El filtro adicional comprueba existencia y tamaño de archivos, campos admitidos por el respaldo y relaciones con datos. No verifica el contenido de cada binario ni la lectura pública. Solo dos de las 32 entradas pasaron sin avisos de adaptación.

**Límites observados.** Los grupos se solapan. En 48 entradas se rechazó algún formato, 15 contienen imágenes en el HTML y 28 requieren el área de código en al menos una propuesta. Se encontraron 198 referencias a archivos, 29 entradas superan 16 MiB, 22 utilizan campos adicionales y una tiene relaciones muchos a muchos con datos. La [plantilla del informe](scripts/informe_editores.html) muestra cifras por modelo, sin títulos, rutas ni HTML de artículos. Se comprobaron los filtros y los anchos de 390 y 1280 px. Pasaron 94 pruebas de Django en SQLite.

**Propuesta para revisión.** Separar altas nuevas de conversiones. Empezar por TC.signostc, cuya muestra pasó ambos filtros, y después los modelos clínicos de TC y el blog. Excluir las novedades sin Admin. Mantener el HTML histórico protegido, comprobar las relaciones y respaldar por separado los archivos grandes antes de ampliar las conversiones. Para las cinco aplicaciones sin datos hacen falta muestras representativas antes de aprobar conversiones. No retirar CKEditor en este bloque.

#### Estrategia para las aplicaciones históricas 7.8.3.5

**Alcance inicial.** Diagnóstico del 9 de diciembre aprobado en el commit 25. Las cifras siguientes son anteriores al piloto. Se conservan las entradas actuales y la forma en que las plantillas públicas las muestran.

Desde PowerShell en `webpage`, con Chrome y Playwright Core de 7.4, ejecutar lo siguiente para obtener únicamente cifras agregadas.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.auditar_historicos
```

El [diagnóstico de Django](scripts/auditar_historicos.py) abre SQLite en modo lectura y copia los registros en memoria. Ensaya un formulario limitado al título, incluye en el envío valores adicionales para los campos protegidos, guarda solo el título con `update_fields`, comprueba el resultado y revierte cada transacción. Después bloquea las escrituras en la copia y vuelve a comprobar la huella del archivo original al terminar.

El [ensayo de Chrome](scripts/auditar_historicos.cjs) recibe los valores por memoria con la red bloqueada. Usa el perfil de texto del [editor de Física RM](frontend/fisicarm/editor.js) como diagnóstico. Comprueba la apertura sin editar y, cuando se activa el editor visual, compara la salida de `getHTML()` con el valor del área de texto. Ningún resultado se guarda en los artículos. Una diferencia de HTML por sí sola no demuestra un cambio visible.

| Aplicación | Registros | Valores con contenido | Área de código | Editor visual | HTML distinto al serializar en modo visual | Con cambios de estilo |
|---|---:|---:|---:|---:|---:|---:|
| TC | 58 | 204 | 178 | 26 | 18 | 14 |
| blog | 29 | 95 | 58 | 37 | 4 | 3 |
| cuestionario | 4 | 4 | 2 | 2 | 0 | 0 |
| Total | 91 | 303 | 238 | 65 | 22 | 17 |

Los 17 valores con cambios de estilo forman parte de los 22 con diferencias. En 224 valores el navegador normalizó saltos de línea antes de editar. En 89 registros se detectó al menos una normalización, una diferencia o el uso del área de código. No son 89 artículos dañados. Las 91 pruebas de título conservaron los campos enriquecidos. Esto respalda excluirlos del formulario de metadatos en el servidor. No basta con ocultarlos mediante CSS.

La auditoría contabilizó 169 campos en 42 modelos y 165 editores en 40 formularios de alta. `TC.novedadestc` y `RM.novedadesrm` no están registrados en Admin. En un formulario sintético de ocho campos el inicializador actual activó solo el primero. Las cinco aplicaciones sin muestras locales (AVANCE, MAS, RM, medicina y placa) requieren casos propios antes de ampliar el piloto. La prueba no inspeccionó producción.

**Diseño aprobado y pasos posteriores**

1. Empezar por [TC.fisicatc](TC/models.py) y su [administración](TC/admin.py). Tiene dos campos enriquecidos, cuatro imágenes independientes y un vídeo. En la copia local hay cinco registros y nueve valores con contenido. Los nueve activaron el respaldo. Probar también ocho editores simultáneos antes de extender el cambio al blog.
2. Distinguir el origen con un campo explícito por entrada, no editable desde el formulario. La migración propuesta marcaría los registros existentes como históricos sin reescribir HTML. El servidor asignaría Tiptap a las altas del nuevo formulario. Ante un origen desconocido o una importación antigua, conservar la protección. No deducirlo de la fecha, del identificador ni de las etiquetas HTML. Una tabla auxiliar evitaría añadir una columna por modelo, pero complicaría la integridad y el seguimiento de borrados.
3. Inicializar cada editor nuevo por separado. Adaptar la validación del servidor a los tipos de contenido de TC. Comprobar enlaces, estilos, imágenes independientes y tablas. Mantener el requisito de OTP y los permisos del modelo. Reabrir las altas con el mismo editor.
4. En registros históricos mostrar el contenido para consulta sin cargarlo en Tiptap. Para cambiar metadatos usar una lista explícita de campos por modelo. Probar aparte la sustitución de imágenes. Mantener la edición histórica excepcional en el entorno local aislado mientras se decide la retirada de CKEditor 4.
5. Para una conversión voluntaria, conservar una copia privada de todos los campos originales y sus huellas. Comparar vistas y recursos lado a lado. Rechazar cambios concurrentes, exigir confirmación y guardar el contenido y su origen en una transacción. Ensayar la restauración antes de permitir conversiones. No aceptar una conversión parcial con una sola marca por entrada.
6. Verificar la lectura pública, los permisos, la conservación de archivos y la vuelta atrás en SQLite y PostgreSQL desechables. Mantener las 40 migraciones históricas que importan `ckeditor.fields` hasta ensayar su compatibilidad en 7.8.3.6. No retirar el paquete ni actualizar en masa el resto de aplicaciones.

#### Ensayo conjunto de despliegue y recuperación 7.9

El commit 29 `2c3ef98` se verificó en GitHub. Este bloque se detiene antes de la fase 8. El 9 de diciembre de 2026 se ejecutaron tres proyectos independientes de Docker Desktop con PostgreSQL 18.6, Gunicorn 20.1.0, Nginx y red interna sin puertos publicados. La referencia reconstruye la revisión `c269782` con diseño v1. No es una imagen del disco de Azure.

**Repetición desde webpage.** Se necesitan las imágenes locales de 7.5 y 7.8, el paquete de diseño v1, la SQLite editorial con sus figuras privadas y el navegador de 7.4. Cerrar la edición mientras se compara el origen. El código candidato sale de HEAD. La prueba conserva en memoria el volcado y el ZIP sintéticos solo hasta terminar.

```powershell
.\.venv\Scripts\python.exe -B -m scripts.ensayar_recuperacion
```

[El lanzador](scripts/ensayar_recuperacion.py) imprime el directorio de resultados bajo `.local`. Abrir `index.html`, elegir página y pantalla y comparar las tres columnas. Cada galería incluye las capturas completas. [La plantilla](scripts/replica/informe_recuperacion.html) enlaza el resumen y las huellas en `informe.json`. Evidencia local de esta ejecución en `.local/recuperacion79-glnn7mks/`. No se incluyen las vistas privadas de los borradores.

1. **Referencia.** [El comprobador interno](scripts/replica/recuperacion.py) necesita el [interruptor del ensayo](scripts/replica/recuperacion.yaml) y valida base, usuario, host, versión y directorio. Crea un artículo de TC con HTML histórico y una imagen de control. Verifica ambos por Nginx y calcula huellas de columnas, filas, secuencias y archivos. Se detienen el proxy y la aplicación antes de tomar `pg_dump -Fc` y la copia de Media y static.
2. **Actualización.** Se comprueban las huellas de las copias. Se carga el volcado con `pg_restore --single-transaction --exit-on-error` en una base vacía, se recupera Media y se regeneran los estáticos mediante collectstatic para evitar arrastrar CKEditor. Se aplican las migraciones, se comprueba la protección del artículo y se ejecutan las pruebas y la transferencia de Física RM. La SQLite original y los medios privados conservan sus huellas.
3. **Fallo y regreso.** Se altera el texto del artículo sintético y su PNG únicamente en la candidata. El ensayo exige detectar cambios en la tabla prevista y en la imagen. Se reconstruye el entorno anterior con otra base y otro volumen, se restauran ambas partes de la copia y se repiten las comprobaciones. La recuperación también se intenta ante un error previo de la candidata, propagando ese error. Esta rama adicional se probó con un fallo simulado del lanzador.

| Medida | Anterior | Actualizada | Recuperada |
|---|---:|---:|---:|
| Python / Django | 3.8.10 / 4.2.11 | 3.12.16 / 5.2.20 | 3.8.10 / 4.2.11 |
| Pruebas superadas / omitidas | 15 / 1 | 98 / 1 | 15 / 1 |
| Rutas HTTP generales | 16 | 17 | 16 |
| Comprobaciones de navegador a 390 y 1440 px | 16 | 20 | 16 |
| Capturas, incluidos avisos de cookies | 18 | 22 | 18 |
| Archivos estáticos / medios públicos | 2.609 / 2 | 1.439 / 2 | 2.609 / 2 |
| Duración local de la etapa, incluida limpieza | 38,3 s | 91,9 s | 37,8 s |

La omisión corresponde al caso conocido de Pensamiento sin imagen en v1. La versión actualizada recibió 16 capítulos, 1.088 bloques, 89 figuras y 34 módulos. Se verificaron 1.138 huellas, la reexportación, la segunda aplicación sin cambios, 70 tablas ajenas intactas durante la transferencia, 83 estáticos y 142 respuestas 404 sin autenticar. En cada ancho se midieron 418 elementos MathML y se probaron 35 paneles. No se publicó contenido. Tras restaurar coincidieron las 69 tablas y sus 376 filas, las secuencias, los archivos, las versiones de los servicios comprobados, la huella del árbol de código, las respuestas HTTP normalizadas y las 18 capturas. Se retiraron los proyectos, redes y volúmenes del ensayo.

**Límites antes de producción.** Los tiempos corresponden al equipo local y a datos sintéticos. No estiman la interrupción de la web real. Una vuelta atrás de este tipo excluye las escrituras posteriores al punto de copia. Antes de un cambio real hay que definir cómo detener o reconciliar esas escrituras, comprobar la recuperación de PostgreSQL de Azure junto a los medios del mismo momento y conservar el código, el entorno, los permisos, la configuración, las tareas y los secretos de la VM por un canal privado. Incluir MediaPrivada y los respaldos externos si existen. La prueba no acredita la restauración de esos recursos reales, la entrega de correo ni las integraciones externas. No se modificaron Azure, la VM, main ni la SQLite editorial.

### 8. Preparación y transición a producción

Situación del 9 de diciembre de 2026. La integración en Git ha terminado. La activación en Azure queda separada. Véase la [guía de operación y recuperación](scripts/RECUPERACION.md).

- [x] **8.1 Auditoría final.** Informe SSH renovado por el propietario el 9 de diciembre. Nginx validado, servicios nginx y gunicorn y socket activos. Portada, JavaScript y CSS respondieron 200 por HTTPS desde la VM. Las rutas públicas observadas corresponden a static y Media. Se revisaron 171 archivos Python sin omisiones y se detectaron dos tareas Python, una con indicios de Drive. Ninguna menciona directamente pg_dump. Verificaciones previas al cambio recogidas debajo.
- [x] **8.2 Protección local.** Copia web de 4.190 archivos, configuración cifrada de 32 archivos y volcado lógico de la base de Django. Se ha optado por la reconstrucción sin contratar instantánea, otra VM ni servidor temporal en Azure.
  - [x] **8.2.1** Configuración reabierta, SSH autenticado y DNS privado contrastado con el servidor oficial. Conexión a PostgreSQL 18.6 mediante el túnel y TLS.
  - [x] **8.2.2** Descarga real con pg_dump 18.6. Archivo cifrado autenticado y SHA-256 cotejado en Windows. Copia fuera de Git.
  - [x] **8.2.3** Restauración real en PostgreSQL temporal sin red. El informe local coincide con la salida del operador. Se comprobaron 69 tablas del esquema public, 105 registros de migraciones y 93 tipos de contenido de Django.
- [x] **8.3 Preparar scripts.** Generar el candidato con diseño v1, comprobar la integridad y preparar el cambio de tráfico y su reversión. Instalación, adaptación a la configuración efectiva y prueba integral en el servidor pendientes.
- [x] **8.4 Integrar en Git.** Avance directo de main en 30 commits sin divergencia. Tras integrar el commit 30, main quedó en `1d00865`. El commit 31 `70cd584` se publicó únicamente en FISICA_RM. Las etiquetas anotadas `v1.0-antes-fisica-rm` y `v2.0-fisica-rm` identifican respectivamente `c269782` y `1d00865`. La primera identifica la referencia Git previa, con diferencias respecto a la VM. El propietario decidió mantener público el repositorio y autorizó el push del commit 31. Los archivos privados permanecen fuera de Git.
- [x] **8.5** Entorno Python separado, ajustes privados y unidad de servicio preparados.
  - [x] **8.5.1** Comprobar arquitectura y recursos. Ensayar Python 3.12.16 en Ubuntu 20.04 con glibc 2.31.
  - [x] **8.5.2** El propietario confirmó «Entorno paralelo verificado» en la VM. El instalador comprobó Python 3.12.16, el entorno nuevo, las raíces TLS y la continuidad del Python anterior y de los procesos principales de Nginx y Gunicorn.
  - [x] **8.5.3** Revisar y fijar las dependencias, probar el lote en Docker e instalarlo en el entorno paralelo. El propietario confirmó las 48 versiones y la continuidad de los procesos principales.
  - [x] **8.5.4** Ajustes y paquete comprobados en Docker. El propietario confirmó que la VM validó la unidad de Gunicorn sin instalarla y que los procesos originales siguieron sin cambios.
- [x] **8.6** Instalar en paralelo y probar en privado las dos versiones, conmutación y recuperación.
- [x] **8.7** Acordar ventana de mantenimiento, renovar copias y validar migraciones, compatibilidad de retorno y transferencia de Física RM.
  - [x] **8.7.1** Restaurar la copia real cifrada en PostgreSQL local aislado.
  - [x] **8.7.2** Ensayar las migraciones y comprobar registros históricos, aplicaciones y referencias de medios.
  - [x] **8.7.3** Verificar transferencia privada, repetición y reexportación de Física RM.
  - [x] **8.7.4** Ensayo de retorno y preparación de Nginx completados. El paquete inicial fallaba al crear entradas antiguas. Véase la corrección de 8.7.4.1.
    - [x] **8.7.4.1** Altas compatibles en las 40 tablas con las migraciones adicionales ensayadas en local.
    - [x] **8.7.4.2** Escrituras de Dash comprobadas y permisos de Gunicorn y Nginx preparados y probados en Docker.
  - [x] **8.7.5** Preparación inmediata y renovación de copias el 9 de diciembre, sin cambiar el tráfico.
    - [x] **8.7.5.1** Reconstruir el paquete de 1.582 archivos con las ocho migraciones de compatibilidad.
    - [x] **8.7.5.2** Verificar la candidata privada en la VM, los 1.442 estáticos, las plantillas y los permisos actuales.
    - [x] **8.7.5.3** Documentar la activación en lectura, el retorno y las condiciones para reabrir la edición.
    - [x] **8.7.5.4** Iniciar la preparación a petición del propietario y renovar las tres copias. La web siguió abierta.
- [x] **8.8** Activar la nueva web únicamente con autorización y comprobaciones favorables.
  - [x] **8.8.1** Preparar la raíz de Media, los estáticos separados y el servicio Gunicorn privado. Verificar el socket y la continuidad de la web anterior.
  - [x] **8.8.2** Confirmar la ventana, cerrar escrituras y comprobar vigencia de las copias. Renovarlas si hay dudas.
  - [x] **8.8.3** Revisar el plan de migraciones y transferir los borradores con autorización específica para la base real.
  - [x] **8.8.4** Validar certificados y configuración real de Nginx. Activar en lectura tras verificar el retorno.
  - [x] **8.8.5** Validar el perfil autorizado de escritura, las subidas nuevas, edición, correo y tareas tras comprobar el sitio en lectura.
- [ ] **8.9** Monitorizar errores, accesos, tareas, recursos y contenido.
  - [x] **8.9.1** Comprobar navegación pública, privacidad de Física RM y acceso al administrador.
  - [x] **8.9.2** Medir memoria, carga, espacio, reinicios y estado de los servicios. Revisar registros, configuración de OTP y TLS de correo.
  - [x] **8.9.3** Verificar la copia posterior al cambio y la restauración de borradores y figuras en Docker.
  - [x] **8.9.4** Identificar y desactivar las dos tareas antiguas sin destino. Verificar el crontab restante y revisar las dependencias de la VM.
  - [ ] **8.9.5** Comprobar la renovación de la hoja compartida. Pendiente de caducidad natural por decisión del propietario.
- [x] **8.10** Retirar del servicio la versión antigua y conservar sus archivos para el retorno autorizado.
  - [x] **8.10.1** Comprobar el funcionamiento público y los registros tras la publicación. Revisión puntual, con una incidencia registrada.
  - [x] **8.10.1.1** Clasificar el aviso aislado de negociación TLS de Nginx. El propietario conoce la incidencia de placa y descarta modificarla en este bloque.
  - [x] **8.10.2** Independizar los medios compartidos del proyecto anterior. Directorio real en `~/Media` y enlace de compatibilidad desde `~/webpage/Media`.
  - [x] **8.10.3** Ensayar en Docker la recuperación sin el entorno antiguo de la VM y reproducir la selección publicada en la base temporal.
  - [x] **8.10.4** Detener y deshabilitar el servicio Gunicorn antiguo y su socket tras verificar la recuperación. Conservar código y entorno.

#### Preparación del intérprete · 8.5

El informe SSH confirmó x86_64, glibc 2.31, dos CPU, 2,1 GiB de RAM disponible, sin swap y 42 GiB libres. La web empleaba Python 3.8.10 y tanto Nginx como Gunicorn estaban activos. No había Python 3.12, uv ni carpeta de la candidata. Antes de ejecutar dos servicios a la vez hay que medir memoria y limitar los procesos.

[Instalador de Python](scripts/preparar_python_vm.py). Se eligió el [binario independiente de Astral](https://github.com/astral-sh/python-build-standalone/releases/tag/20261208) para evitar compilar en la VM y modificar el Python del sistema. El archivo comprimido queda fuera de Git. Se comprueba su SHA-256 en ambos extremos. La ruta del intérprete es `~/webpage_nueva/python/bin/python3.12` y la del entorno es `~/webpage_nueva/entorno`. El instalador solo crea el directorio si está libre. Si hay un error se debe inspeccionar antes de reintentar. No borrar la instalación anterior.

Desde PowerShell, en webpage, ejecutar `.\.venv\Scripts\python.exe -B scripts\preparar_python_vm.py --ensayar` con Docker Desktop y la imagen fijada de Ubuntu 20.04. El ensayo usa un directorio temporal sin red. Para instalar, sustituir `--ensayar` por `--instalar usuario@servidor` desde una terminal interactiva con la huella SSH conocida. Se comprueban SSL, SQLite, compresión, pip y los identificadores de los procesos principales. Un segundo ensayo con certificados montados y servicios simulados verificó la configuración de raíces TLS. El candidato necesitará cargar `entorno-tls.conf` en su servicio y definir SSL_CERT_FILE al usar manualmente el intérprete. La instalación de paquetes se recoge en el apartado siguiente. La unidad de Gunicorn de la candidata sigue pendiente.

Antes de publicar, comprobar la cobertura de seguridad del sistema. El [soporte estándar de Ubuntu 20.04](https://ubuntu.com/20-04) acabó en mayo de 2025. Revisar si hay cobertura ESM y planificar el mantenimiento del sistema por separado.

#### Dependencias y pruebas de compatibilidad · 8.5.3

El 9 de diciembre de 2026 se revisaron las fichas de PyPI para las 53 versiones instaladas en la réplica de referencia, incluido pip. Veinte tenían al menos un aviso no retirado. Se preparó el [lote de 48 distribuciones](requirements-production.txt) con versiones exactas y SHA-256. La consulta específica de las 48 versiones no devolvió avisos vigentes. Es una comprobación puntual de metadatos de PyPI, sin garantía sobre vulnerabilidades desconocidas o componentes externos. Los entornos históricos conservan sus propios requisitos. Véase la [guía reproducible](scripts/DEPENDENCIAS.md).

Se ensayó la instalación sin red en una imagen local de Ubuntu 20.04 con el mismo Python 3.12.16 portátil. Se añadió tzdata tras reproducir la ausencia de zonas horarias. Se adaptó el buscador a googletrans asíncrono y se conservó el cliente síncrono anterior. El acceso OTP de prueba identifica el dispositivo explícitamente y comprueba la denegación de acceso con solo la contraseña.

- Docker con Django 5.2.20, PostgreSQL 18.6 temporal, Gunicorn 27.0.1 y Nginx. Cargaron las 11 aplicaciones propias. Pasaron 101 de 102 pruebas, con una omisión conocida en Pensamiento sin imagen del diseño v1. Se comprobaron 17 respuestas HTTP y no se detectaron cambios de modelos pendientes. Las migraciones y collectstatic se ejecutaron solo en la réplica.
- Desarrollo local con la instalación histórica. Pasaron las 101 pruebas de Django y las 52 de JavaScript. Persisten los avisos de pkg_resources en el entorno anterior y de paginación sin orden explícito en cuestionario.
- VM. El propietario ejecutó el instalador por SSH y confirmó el inventario exacto, pip check y los procesos principales sin cambios. No se instaló ni actualizó Ubuntu. No se arrancó la web nueva, no se cambió la base de producción ni se reiniciaron los servicios.
- El commit 32 `9deafd0` se publicó únicamente en FISICA_RM. main sigue en `1d00865`.

#### Configuración privada y servicio preparado · 8.5.4

El paquete local parte del commit 32, superpone el diseño v1 y añade los [ajustes de la candidata](Webb/settings_produccion.py) y el campo histórico compatible con las migraciones. Ver [preparación y comprobación](scripts/RECUPERACION.md). El ZIP tiene 1.572 archivos. Se excluyeron los medios, los secretos y los ajustes de ensayo. Tiptap se activa para Física RM y las ocho aplicaciones históricas contempladas.

El preparador SSH contrastó la zona privada de Azure, el servidor oficial y la resolución en la VM. Los datos mínimos de conexión y una clave de sesión independiente se guardan en la VM con modo 0600 dentro de un directorio 0700. Las carpetas de preparación, borradores, transferencias, respaldos y estáticos se han separado. La unidad sin habilitar queda en `~/webpage_nueva/preparacion/gunicorn-rm.service`. El propietario confirmó la validación con systemd-analyze y la continuidad de los procesos de Nginx y Gunicorn.

El ensayo del ZIP sin red cargó 20 aplicaciones y leyó 124 migraciones sin ejecutar ninguna. Se comprobó el rechazo de permisos inseguros, destinos distintos y solapamiento de directorios. Se recogieron los estáticos en el entorno temporal y se probó el formulario del administrador a través del socket Unix, con redirección HTTP y rechazo de un dominio ajeno. Sigue abierto el aviso security.W004 sobre HSTS. No se conectó el candidato a PostgreSQL de producción ni se instaló el código en la VM.

El commit 33 `ffaad00` se publicó y verificó en FISICA_RM. main sigue en `1d00865`.

#### Ensayo privado y recuperación · 8.6

El 9 de diciembre se instaló en la VM el mismo ZIP privado de 8.5.4. [El lanzador](scripts/ensayar_vm.py) comprueba su huella y abre el túnel. [El supervisor](scripts/produccion/previa.py) coteja el contenido, alterna las configuraciones del proxy de ensayo y comprueba la continuidad de los servicios originales. [Los ajustes](scripts/produccion/ajustes_previa.py) y [los datos sintéticos](scripts/produccion/datos_previa.py) aíslan las escrituras. La unidad de producción queda sin instalar. No se modificaron Ubuntu, el enrutamiento público ni PostgreSQL.

- [x] **8.6.1** Verificados 1.572 archivos del paquete en `~/webpage_nueva/codigo`.
- [x] **8.6.2** Recopilados y cotejados 1.442 estáticos. Se contrastaron los bytes servidos de JS, CSS, Tiptap y una imagen de prueba. Las rutas privadas devolvieron 404. Host ajeno y POST se rechazaron.
- [x] **8.6.3** Segundo Gunicorn con un trabajador y Nginx privado por sockets Unix. HTTPS interno con certificado temporal. SQLite desechable para migraciones, rechazo sin OTP, acceso con OTP y guardado de un bloque de texto.
- [x] **8.6.4** [Chrome por SSH](scripts/verificar_previa.cjs) recorrió seis páginas a 390 y 1440 px, sin desbordamiento horizontal ni excepciones de página. El control de tiempo cambió Mz del 10,5 % al 96,4 % en ambos tamaños. Se abrieron los 34 paneles del laboratorio a 1440 px. No se probaron todas las combinaciones de parámetros.
- [x] **8.6.5** Secuencia privada anterior → nueva → anterior → nueva → anterior, con parada y arranque de la candidata. El propietario confirmó el cierre y el retorno. Los PID principales originales se conservaron. Una conexión del navegador mantuvo el cliente SSH en espera tras el retorno. Se cerró únicamente ese cliente y se comprobó que el puerto 8765 quedó libre. Se ensayó la corrección del lanzador en Windows con dos procesos locales, normal y retenido, sin repetir la conexión a la VM.

| Proceso en la VM | RSS en MiB | CPU durante las consultas, % de un núcleo |
|---|---:|---:|
| Gunicorn nuevo | 105 | 88,6 |
| Nginx privado | 9 | 5,5 |
| Gunicorn original | 440 | 0,0 |
| Nginx original | 44 | 0,0 |

Quedaban 1.985 MiB disponibles. RSS puede contar memoria compartida varias veces. Las consultas se dirigieron a la candidata. La muestra no permite comparar rendimiento ni estimar capacidad concurrente.

[Docker sin red](scripts/produccion/probar_previa.py) con [Nginx aislado](scripts/produccion/Dockerfile.previa) verificó el rechazo de un ZIP truncado, dos recorridos, la limpieza temporal y la conservación de cambios en destino. La respuesta anterior se simuló en Docker. En la VM se consultó la portada real con su CSS y JS por HTTPS local.

**Seguimiento tras el commit 34.** Seguir la [guía de recuperación](scripts/RECUPERACION.md). Antes de publicar faltan el acceso mínimo del Nginx público a los recursos, la configuración definitiva de HTTPS y HSTS y la prueba de las dos versiones contra una copia del esquema migrado con sus medios. Revisar roles, tareas e integraciones y renovar copias en una ventana acordada. El retorno privado no demuestra la reversibilidad de escrituras de producción.

#### Restauración, migraciones y transferencia · 8.7.1–8.7.3

El commit 34 `830aa92` se publicó y verificó en FISICA_RM. main sigue en `1d00865`. [Guía de repetición](scripts/RECUPERACION.md). El commit 35 se publicó tras la revisión.

**8.7.1.** El [lanzador de Windows](scripts/ensayar_migraciones.py) verifica las huellas SHA-256, autentica la copia cifrada en memoria y entrega los datos por entrada estándar. [La imagen](scripts/produccion/Dockerfile.migraciones) combina los binarios de la candidata con PostgreSQL 18.6 en Debian Bookworm. Se usó el paquete exacto de 8.6. Se comprobó el contenedor local sin red, sin persistencia de logs Docker, con sistema de archivos de solo lectura y datos temporales en memoria. Se recuperaron las 69 tablas, 105 migraciones registradas y 93 tipos de contenido de la copia del 9 de diciembre. Los permisos y propietarios reales no se reprodujeron.

**8.7.2.** [El ensayo](scripts/produccion/migraciones.py) rechazó inicialmente el plan real porque el primer esquema sintético ya incluía la migración de OTP. Se compararon las migraciones del ZIP de la VM con las del paquete nuevo y se revisó el código de `otp_totp.0003_add_timestamps`. Añade fechas de creación y último uso que admiten nulos. Se corrigió el origen sintético y se comprobó el conjunto exacto de 20 migraciones, nueve de Física RM, diez de edición y respaldo y una de OTP. En el ensayo sintético también se comprobó el rechazo de un plan incorrecto y la detección de una fila eliminada deliberadamente.

| Comprobación sobre la copia real | Resultado |
|---|---|
| Esquema | 74 tablas y 125 migraciones registradas tras aplicar el plan. Ninguna pendiente. |
| Comparación de columnas previas | Se conservaron las 4.850 filas previas. En las tablas de migraciones, tipos de contenido y permisos se permitieron altas. |
| Procedencia editorial | 726 registros con el origen histórico esperado. |
| Aplicaciones | Se consultaron los modelos de las 11 aplicaciones y las diez rutas de prueba devolvieron 200. |
| Medios | 1.144 rutas distintas en campos de archivo, todas presentes en el inventario del ZIP. No se validaron enlaces internos de HTML ni el contenido visual de cada fichero. |

**8.7.3.** [El exportador local de ensayo](scripts/origen_migraciones.py) lee SQLite en modo de solo lectura, la clona en memoria y compara las huellas de la fuente y sus imágenes antes y después. Se importaron como borradores 16 capítulos, 1.088 bloques, 89 figuras y 34 fichas, con 50 bloques de ecuación. Se verificaron 1.138 huellas, la protección anónima, las vistas con OTP y los bytes de las figuras. La reexportación coincidió con el contenido original y la repetición no alteró registros ni archivos. Las 70 tablas externas conservaron sus filas. El informe local se guarda en `.local/resultado_87.json`.

**Historial de Dash.** La copia real ya registraba `django_plotly_dash.0003_auto_20230611_0957`. La distribución 2.5.1 instalada en la candidata contiene solo 0001 y 0002. Así se explica la diferencia entre las 124 migraciones del ensayo sintético y las 125 registradas en la copia real tras migrar. La entrada se ha conservado. El plan de Django terminó sin migraciones pendientes y la lectura de modelos funcionó. La operación y los tipos de ambas versiones se comprobaron en 8.7.4. No borrar el registro ni simular migraciones.

**Límites.** El ensayo utiliza un rol local privilegiado y otra distribución Linux. No sustituye a la validación de permisos, la prueba de retorno de la aplicación antigua ni la comprobación de Nginx en la VM. Las copias de base y archivos proceden de distintos momentos del día. No se ejecutaron acciones en producción.

#### Compatibilidad de retorno y Nginx · 8.7.4

El commit 35 `ff6ceca` se publicó y verificó en FISICA_RM. main sigue en `1d00865`. [Procedimiento de repetición](scripts/RECUPERACION.md). El commit 36 y su corrección se publicaron tras la revisión.

**Resultado para decidir.** Se puede ensayar el retorno de lectura tras migrar y transferir. El alta desde la versión anterior falla. No activar en público hasta tener controladas las escrituras de ambos procesos, la edición, las tareas y los permisos. Se propone mantener la edición cerrada durante un retorno de emergencia. Si se necesita volver con edición, aprobar y ensayar aparte la compatibilidad completa antes de migrar.

- [Auditoría por SSH](scripts/produccion/auditar_retorno.py). La VM contiene la migración histórica de Dash. Modifica los identificadores de DashApp y StatelessApp. En la copia real, ambas claves y la relación son bigint. Ambos ORM esperan integer. Las claves primarias, relaciones y restricciones únicas comprobadas existen. Se conservó la migración y el esquema. Antes de admitir escrituras de Dash conviene revisar altas y rangos de identificadores. No reducir los tipos ni falsear el historial.
- La consulta de solo lectura confirmó uso y creación sobre public, privilegios efectivos de propietario y lectura, alta, cambio y borrado en las 69 tablas y uso de las 68 secuencias. No garantiza permisos sobre objetos futuros. El rol actual permite escritura.
- [Lanzador](scripts/ensayar_migraciones.py) y [ensayo](scripts/produccion/migraciones.py). Se restauró de nuevo la copia cifrada en un [contenedor sin red](scripts/produccion/Dockerfile.retorno). Los dos intérpretes recibieron [ajustes de prueba](scripts/produccion/ajustes_retorno.py) y usaron la misma base PostgreSQL 18.6 después de las 20 migraciones y la transferencia. Se empleó el código histórico del ZIP de la VM y la réplica de dependencias de Python 3.8.10 con Django 4.2.11. No es una reproducción del SO de Azure.
- [Lector anterior](scripts/produccion/lector_anterior.py). Se consultaron 54 modelos y ocho rutas. El portal externo recibió una respuesta simulada. Django 4.2 leyó el HTML Tiptap de una entrada artificial y actualizó su título con reversión. Un alta falló por ausencia de editor_origen, obligatorio sin valor predeterminado en PostgreSQL en 40 tablas. En una tabla se probó un valor predeterminado temporal histórico. Funcionó el alta y se revirtió la transacción. No se demostró que CKEditor pueda reeditar sin pérdida el contenido de Tiptap.
- [Ensayo HTTPS](scripts/produccion/retorno.py). Dos Gunicorn, Nginx y un enlace temporal permitieron pasar de anterior a nueva y volver a anterior. Se verificaron portada, versión, JS, CSS, imagen sintética, redirecciones, restricciones de acceso y conservación de las filas. Los procesos HTTP usaron conexiones de solo lectura. Se ejecutaron además las nueve pruebas simuladas del conmutador.
- [Plantilla](scripts/produccion/sitio.conf.in) y [generador](scripts/produccion/sitios.py). Se prepararon dos sitios de transición y el sitio de operación de la candidata por separado. Los tres pasaron nginx -t en Docker con certificados e inclusiones de ensayo. Con base sintética, el perfil normal entregó el formulario y la cookie y rechazó un POST sin CSRF. No se instalaron en la VM. Siguen pendientes los permisos efectivos del socket y los estáticos, la configuración real de Certbot y los servicios y la validación previa a la activación.

#### Altas antiguas, Dash y permisos · 8.7.4.1 y 8.7.4.2

El commit 36 `1d4ebfa` y la corrección independiente `f1ec1a3` se verificaron en GitHub. La corrección incorpora el enlace del lanzador con la prueba de retorno. El bloque siguiente queda pendiente de revisión para el commit 38. [Instrucciones de ensayo y recuperación](scripts/RECUPERACION.md).

**8.7.4.1.** Ocho migraciones de AVANCE, MAS, RM, TC, blog, cuestionario, medicina y placa usan la [operación PostgreSQL común](Webb/migracion_origen_v1.py). El valor predeterminado de la base cubre únicamente una omisión del campo. Se respeta el origen indicado por Django nuevo. El ensayo conserva la SQLite de trabajo y superpone las migraciones al ZIP de 8.6 únicamente dentro del contenedor.

- Se reprodujo el error sin la ampliación. Con ella se aplicaron 28 migraciones sobre la copia real, hasta 133 registradas. Se deshicieron y reaplicaron únicamente las ocho nuevas. Se conservaron las 4.850 filas previas y los 726 orígenes históricos.
- [Pruebas de escritura](scripts/produccion/compatibilidad.py). Django 4.2 creó 40 entradas con origen histórico y Django 5.2 creó 40 con Tiptap mediante los modelos. Las altas de prueba se revirtieron. Se verificaron las filas después del recorrido HTTPS anterior → nueva → anterior. El nuevo resultado supera la limitación de altas detectada en 8.7.4. No acredita la reedición con CKEditor de todos los documentos nuevos.
- En SQLite pasaron las 101 pruebas de Django con Webb.settings_test y makemigrations --dry-run --check no detectó cambios pendientes. Se observaron avisos de pkg_resources y paginación sin orden explícito.

**8.7.4.2.** Las dos versiones de Dash crearon, consultaron, modificaron y eliminaron registros relacionados con identificadores de secuencia dentro del rango de 32 bits. Se conservan las claves bigint de la copia real. No se validaron identificadores fuera de ese rango ni se cambió la migración histórica.

- El [perfil de almacenamiento](Webb/settings_archivos.py), el [complemento de Gunicorn](scripts/produccion/archivos.conf.in) y el [generador](scripts/produccion/sitios.py) separan los permisos públicos y privados. Los perfiles de Nginx permanecen separados.
- [Ensayo de permisos](scripts/produccion/probar_permisos.py). Con dos identidades Linux en Docker se cotejaron 1.442 estáticos y se verificaron los modos, el socket, la lectura HTTPS del formulario y del archivo público y la protección de los privados. El ensayo usó permisos Linux y comprobó las rutas del complemento. No ejecutó systemd.
- Antes de la activación falta empaquetar y verificar los archivos nuevos, comprobar el grupo de Media y los permisos efectivos de la VM, validar systemd y Nginx y decidir expresamente la apertura de escrituras. La configuración de PostgreSQL sigue en lectura. No se modificaron Azure, la VM, la base real ni el tráfico. La ventana y la renovación de copias pertenecen a 8.7.5.

#### Preparación privada y copias · 8.7.5

El 9 de diciembre de 2026 se inició la preparación inmediata. Las copias abarcan de 19:28:51 a 19:30:30 de Madrid. Los 90 minutos propuestos son un margen de planificación. La activación pública sigue pendiente de autorización. [Procedimiento y criterios de retorno](scripts/RECUPERACION.md#preparación-de-la-ventana--875).

En la VM se validaron el paquete del commit 38, SQLite temporal, OTP, edición, 34 simuladores, unidad base y combinada y tres perfiles de Nginx con TLS temporal. Los procesos originales se mantuvieron. www-data puede leer los 1.361 medios, sin incidencias ni permisos de modificación, accede al socket antiguo y no lee los directorios privados comprobados. Media aún no cumple simultáneamente grupo www-data y setgid. Comprobar la herencia en subdirectorios existentes antes de admitir nuevas subidas. No se modificaron permisos ni servicios de producción.

#### Servicio privado y estáticos · 8.8.1

La VM verificó la instalación de la candidata de 8.7.5. El nuevo servicio arrancó en privado con la unidad base en lectura y sin habilitarse al reiniciar. Su socket devolvió 301. El usuario de Nginx leyó 1.361 medios y 1.442 estáticos sin poder modificarlos ni acceder al código o a la configuración privada. El grupo www-data y el modo 2750 se aplicaron únicamente a la raíz de Media. No hubo escritura de imágenes de prueba en producción.

Los PID originales permanecieron estables y se obtuvo HTTPS 200 en la portada, JavaScript y CSS anteriores. Siguen pendientes la ventana con escrituras cerradas, migraciones, transferencia, conmutación y comprobación de altas reales. [Verificación y retorno](scripts/RECUPERACION.md#gunicorn-privado-y-estáticos--881).

#### Intervención continua · 8.8.2–8.8.5

El propietario autorizó ejecutar en un bloque el cierre, las copias, las 28 migraciones, la importación como borradores, la conmutación y la reapertura condicionada a las verificaciones. Se preserva la instalación anterior y la programación de las dos tareas diarias de las 02:00 UTC. [Secuencia, límites y retorno](scripts/RECUPERACION.md#ventana-continua-de-producción--882-a-885).

El ensayo aislado ejecutó el plan en una transacción, comprobó las filas anteriores y los valores predeterminados y aplicó los borradores en la transacción independiente del importador. El perfil de operación superó la prueba de escritura temporal, acceso y permisos de archivos sintéticos. Los dos primeros intentos en la VM se detuvieron antes del cierre y de cualquier migración. Se corrigieron la comparación del extremo de red de Azure y la ruta de importación de Django 4.2.

**Resultado en producción el 9 de diciembre de 2026, hora de Madrid.** A las 19:55:08 se confirmó la lectura y a las 19:56:48 la restauración aislada de las copias. Las tres huellas coincidieron. Se confirmaron 28 migraciones, 40 valores históricos y conservación de las filas previas. Se importaron como privados 16 capítulos, 1.088 bloques, 89 figuras y 34 fichas, con 1.138 huellas. Se verificaron la escritura temporal revertida, las subidas sintéticas y el acceso al panel.

A las 19:57:21 se confirmó la activación y la reapertura. Desde fuera de la VM se obtuvo HTTP 200 con la versión nueva en portada, índice, contacto, Física RM, laboratorio, JS, CSS y acceso al administrador. La ruta privada devolvió 404. La biblioteca y el laboratorio no muestran borradores. Se mantiene la instalación anterior para recuperación y cron. Pendientes para la revisión del propietario y 8.9 el acceso real con OTP, la entrega de correo, las tareas nocturnas y la observación de errores y recursos. No retirar la web antigua.

#### Seguimiento posterior al cambio · 8.9

La auditoría inicial de las 20:04 de Madrid encontró activos Nginx, los dos Gunicorn y cron. El nuevo Gunicorn utilizaba 91 MiB, sin reinicios automáticos. Quedaban 1.982 MiB de RAM y 42.191 MiB de disco. La negociación TLS de correo funcionó sin autenticar ni enviar mensajes. La biblioteca y el laboratorio devolvieron los avisos de contenido sin publicar. Las dos rutas privadas de prueba devolvieron 404. La comprobación de migraciones pendientes dio cero.

La segunda lectura a las 20:10:47 de Madrid clasificó 213 respuestas desde la activación. Se contaron 187 de tipo 2xx, 14 de tipo 3xx, diez 404, un 403 y un 405. No se observaron 5xx ni alertas en la muestra de Nginx, Gunicorn nuevo y cron. Se confirmó uso de OTP de personal autorizado tras el cambio. El nuevo Gunicorn utilizaba 98 MiB, con 2.018 MiB de RAM disponible en la VM. Cron registró dos inicios de tareas web en las 24 horas anteriores y ninguno después de la activación. No se ha comprobado el resultado de las próximas ejecuciones.

A las 20:08 se inició una copia nueva con la web abierta. A las 20:10 se comprobó su restauración local sin red. Se verificaron 74 tablas, 133 migraciones, 11 aplicaciones, diez rutas y 1.233 referencias a medios sin ausencias. El contenido privado conservó 16 capítulos, 1.088 bloques, 89 figuras y 34 fichas. [Procedimiento y límites](scripts/RECUPERACION.md#observación-y-recuperación-tras-la-activación--89).

La dirección habitual de la hoja de estilos compartida devolvió en Cloudflare una copia idéntica a la versión previa. La consulta con parámetro único coincidió con el nuevo paquete. Afecta al resaltado del menú y márgenes adaptables. No se purgó la caché. Para próximos cambios se propone versionar las URL de los recursos que cambien. Antes de retirar la instalación anterior, comprobar el ciclo de las 02:00 UTC y las dependencias de las dos tareas.

#### Comprobación tras publicar · 8.9.5 y 8.10.1

El commit 43 `3675c9e` quedó publicado en FISICA_RM. El 9 de diciembre, la URL habitual de `radiologymodels-v1.css` devolvió 10.768 bytes desde la caché. Con una clave nueva se recibieron los 11.611 bytes esperados y coincidió el SHA-256 del manifiesto. El propietario prefiere esperar. No se purgó Cloudflare. El valor observado de `max-age=14400` no permite fijar la hora de renovación de todos los nodos.

Desde la raíz del proyecto en PowerShell, repetir el [control externo](scripts/comprobar_publicacion.py) cuando caduque la caché. Cerrar 8.9.5 cuando las dos respuestas coincidan con el manifiesto. Quitar `--solo-css` para repetir todo el recorrido de la publicación inicial. El script devuelve un estado de error mientras haya discrepancias.

```powershell
.\.venv\Scripts\python.exe -B scripts/comprobar_publicacion.py .local/candidato875-6f09ee4/manifiesto.json --solo-css
```

La portada, el índice, la biblioteca y el laboratorio enlazaban la hoja compartida. Se verificaron 15 páginas de capítulo, 34 de experimento, 88 figuras con respuesta de imagen y 37 CSS y JavaScript de Física RM enlazados directamente, idénticos al paquete. Esta comprobación HTTP no ejecuta los controles interactivos ni evalúa la exactitud científica.

En la [auditoría de la VM](scripts/produccion/auditar_89.py) de las 20:42:47 de Madrid había 15 capítulos visibles de 15, 1.085 bloques, 88 figuras sin ausencias y 34 fichas publicadas. El autor retiró el capítulo de prueba. Sus tres bloques y una figura en SQLite explican la diferencia con la copia de borradores. Mantener la copia anterior. La verificación de recuperación de 8.10.3 debe contemplar estas diferencias y las 1.138 huellas de transferencia que siguen registradas.

Nginx, Gunicorn nuevo y cron activos, sin reinicios automáticos ni alertas en la muestra. Gunicorn nuevo usaba 119 MiB. Quedaban 1.995 MiB de RAM y 42.190 MiB de disco. Cero migraciones pendientes y cero tareas web de las 02:00 UTC. Se confirmaron uso de OTP y TLS de correo. El servicio anterior continúa activo para el retorno.

Desde la activación hasta las 20:43:37 se clasificaron 1.046 respuestas, incluidas las comprobaciones propias. Hubo 931 de tipo 2xx, 88 de tipo 3xx, 26 de tipo 4xx y un 500 en una petición GET a las 20:26:59. La ruta corresponde a [la vista de placa de abdomen](placa/views.py#L33). Con SQLite en memoria, consultar un identificador inexistente reproduce un 500 por `caso_placa_abdomen.DoesNotExist`. Falta confirmar la causa real. La última lectura registró también un error en el archivo de Nginx que no figuraba en la lectura de las 20:42:47, sin relación demostrada con aquel 500.

#### Medios y continuidad del servicio · 8.10.1.1–8.10.4

Publicado el commit 44 `11571e0` en FISICA_RM. El único error registrado por Nginx hasta la inspección de 8.10.1.1 fue una negociación TLS fallida a las 19:43:18 UTC. No se deduce su causa ni una relación con la consulta anterior. El autor conoce el error de placa y pidió dejarlo fuera. No se modificaron placa, certificados ni políticas TLS.

La [prueba de recuperación](scripts/RECUPERACION.md#medios-independientes-y-retirada-reversible--810) terminó a las 20:50:30 de Madrid. La copia de las 20:08 se restauró sin red con 74 tablas, 133 migraciones, 11 aplicaciones, 1.233 referencias sin ausencias y diez rutas generales. Sobre esa restauración se reprodujo la selección editorial en una transacción temporal revertida. Pasaron 137 rutas adicionales. El contenido original de la copia sigue en borrador. Una recuperación real debe conciliar los cambios posteriores.

El traslado comprobó las 1.361 huellas antes y después, los permisos de systemd, la ruta de Django y la respuesta HTTPS. El proceso verificó que el servicio anterior y su socket quedaron inactivos y deshabilitados y volvió a probar HTTPS. Desde el exterior, la portada, el índice, la biblioteca y el laboratorio devolvieron 200 con la marca de versión nueva. Seis imágenes de ecografía solicitadas por `/img/` con fallo de caché (MISS) coincidieron con el ZIP local. Las 88 figuras de Física RM se sirven por separado. Se verificaron también 15 capítulos, 34 experimentos y 37 recursos propios.

La lectura independiente posterior confirmó que los nombres y contenidos de los 1.361 archivos coinciden con el ZIP de las 20:08. El SHA-256 del inventario ordenado fue `b9b3f0c86b5449e143e7075fb19713970268e4235232c0db1a8adc0875e5d7f6`. El enlace de compatibilidad es correcto. No hay enlaces dentro de Media. Nginx validó su configuración y ambos perfiles apuntan al directorio real.

El servicio y el socket anteriores quedaron inactivos y deshabilitados. El archivo `/run/gunicorn.sock` permanece sin escuchas ni proceso principal. Nginx y gunicorn-rm están activos y habilitados, con una escucha en `/run/gunicorn-rm/web.sock`. A las 19:54:05 UTC Nginx registró una conexión HTTP fallida a ese socket por ausencia del archivo, compatible con el reinicio. No se repitió en la muestra posterior. No se determinó el código final entregado a ese cliente.

Se conservan los archivos de la instalación antigua. La restauración aislada usa Docker, pero la extracción de configuración y ciertas consultas de las herramientas históricas siguen usando `~/webpage` y `appprojectenv`. No eliminar esas carpetas. La renovación natural del CSS continúa pendiente.

#### Organización y tareas obsoletas · 8.9.4

Las dos órdenes de las 02:00 UTC apuntaban a programas ausentes. Se comentaron las dos entradas tras comprobar el horario, intérprete y rutas, conservando el resto del crontab. Cron sigue activo. Ya no procede esperar el siguiente ciclo de esos programas. El propietario mantiene las copias existentes y descarta añadir copias o programaciones nuevas. [Mapa de la VM y recuperación del crontab](scripts/RECUPERACION.md#organización-de-la-vm-y-cron--894).

Mantener el código y los archivos en sus ubicaciones actuales. Antes de retirar el servicio anterior, revisar el retorno, las rutas de Media en ambos perfiles de Nginx y Django, las excepciones de escritura de systemd y los scripts de recuperación que usan el entorno histórico. La retirada requiere autorización independiente.

#### Protección local de la configuración · 8.1 y 8.2

El [procedimiento](scripts/RECUPERACION.md) combina el informe de solo lectura y una descarga privada por SSH. Se separan archivos, configuración y base de datos. El script captura los dos .env, la configuración legible de Nginx, las unidades de servicio, el cron del usuario, paquetes y permisos. Comprueba por HTTPS local la portada y dos estáticos. Informa de omisiones y de la versión de pg_dump sin conectarse a PostgreSQL. La copia de configuración requiere conservar la frase fuera del equipo y probarla al reabrir el archivo. La pérdida del disco requeriría reconstruir Linux y recuperar las dependencias externas.

**Revisión antes de la transición.** Las dos tareas deben revisarse en privado para confirmar sus dependencias y evitar duplicarlas. Los dos .env tienen modo 0664, que permite lectura a otros usuarios locales si pueden atravesar las carpetas. Revisar los consumidores antes de restringir permisos. DB_PORT sigue sin confirmación explícita. PostgreSQL está en Azure. La unidad local inactiva es coherente con este diseño. Ningún permiso, tarea ni servicio se ha modificado.

**Base de datos.** El cliente 12 de la VM no admite el servidor 18.6. Se ensayaron pg_dump y pg_restore 18.6 en Docker local, sin red y con almacenamiento temporal. Se recuperaron dos tablas sintéticas relacionadas y coincidieron las tres filas de la consulta conjunta. El ensayo posterior de extremo a extremo usó un servidor TLS local, una configuración ficticia y tres tablas, incluida una de 80.000 filas. Se probó el cifrado en flujo, la restauración en un contenedor sin red y el rechazo de una frase errónea y de un archivo manipulado. El ensayo simula el túnel con un puerto de loopback. El 9 de diciembre, el propietario ejecutó la descarga real y la restauración aislada. El archivo de PostgreSQL ocupa 32.743.369 bytes y permanece separado de la configuración. Se comprobó su SHA-256 y se contrastó el informe de restauración con la salida de la terminal. El ensayo omitió propietarios y permisos originales. Antes de desplegar queda probar la aplicación con los medios correspondientes, revisar roles, permisos e integraciones y renovar las copias en una ventana coordinada.

#### Evidencias y límites

La comparación con la copia del día encontró 17 diferencias en 1.434 rutas compartidas con el antiguo main tras normalizar saltos de línea, sin Media. Al reconstruir el diseño v1 quedan cuatro diferencias entre 1.435 rutas compartidas con esa reconstrucción. Corresponden a `cuestionario/tests.py`, `cuestionario/views.py`, `static/main.js` y `static/assets/css/style.css`. Mantener la lectura de credenciales por configuración y revisar el secreto histórico de la VM por separado. El ZIP de 4.190 archivos pasó la verificación global e individual. Está fuera de Git y no incluye sistema, entorno virtual, secretos de configuración ni la base de datos.

Azure mostró un disco de sistema de 64 GB sin instantánea asociada y ningún almacén de Recovery Services en la suscripción consultada. PostgreSQL Flexible 18 tenía siete copias, retención de siete días y redundancia geográfica desactivada. La última completa observada era del 9 de diciembre a las 08:48 CET. Confirmar de nuevo la ventana de restauración antes de cualquier intervención.

El paquete local contiene 1.569 archivos, sin contenidos de la VM. Se verificaron los bytes y la huella, y Django 5.2 pasó `check` con ajustes de ensayo en un contenedor sin red. Las nueve pruebas Linux de la conmutación simulan Nginx, systemd y HTTPS. El commit 31 agrupa las herramientas de 8.1–8.4 y sus pruebas. Los archivos privados permanecen fuera del repositorio. La puesta en marcha en Azure sigue pendiente.

## Cierre documental del 9 de diciembre de 2026

- [x] Integrar en main el trabajo hasta el commit 45 `9d6539d` y comprobar la coincidencia con FISICA_RM en GitHub.
- [x] Entregar fuera del repositorio el informe Word y el registro Markdown de la revisión integrada. Separar la copia del Escritorio, la instalación histórica de la VM y los medios activos.
- [ ] Propuesta pendiente de autorización. Antes de eliminar la instalación histórica, medir su espacio sin seguir enlaces, revisar archivos exclusivos, adaptar los inventarios y la extracción de copias, y ensayar la recuperación del estado publicado sin depender de la carpeta antigua. Mantener el mecanismo de retorno hasta disponer de una alternativa verificada.

## Comandos de referencia para desarrollo local

Ejecutar desde `webpage` en PowerShell. La configuración de prueba utiliza SQLite en memoria.

```powershell
# Identificar la rama activa y los cambios de trabajo.
git status --short --branch

# Validar la configuración aislada sin cargar la base local de contenidos.
.\.venv\Scripts\python.exe -B -m django check --settings=Webb.settings_test

# Ejecutar las pruebas Django con datos de prueba.
.\.venv\Scripts\python.exe -B -m django test --settings=Webb.settings_test --noinput

# Comprobar el cálculo físico con Node sin instalar dependencias.
node --test FISICARM/relajacion.test.mjs FISICARM/eco.test.mjs FISICARM/practicas.test.mjs FISICARM/ampliacion.test.mjs FISICARM/catalogo.test.mjs

# Detectar si faltan migraciones sin generar archivos.
.\.venv\Scripts\python.exe -B -m django makemigrations --check --dry-run --settings=Webb.settings_test
```

La auditoría inicial pasó siete pruebas. Es una referencia histórica. Registrar el resultado real de cada ejecución posterior.
