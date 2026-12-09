# RadiologyModels · Física RM

## Punto de partida

El primer objetivo es que un lector pueda abrir **Física RM**, leer un capítulo y probar la relajación T1 y T2 en la misma página. El laboratorio ofrecerá el mismo experimento por separado. Ambos accesos serán públicos.

La rama de trabajo es `FISICA_RM`, creada desde `main` en `c269782`. La raíz del repositorio es `webpage/`. Consulta [el registro de cambios](CHANGELOG.md) para distinguir lo realizado de las propuestas.

## Cómo trabajaremos

Seguir [AGENTS.md](AGENTS.md) y agrupar subtareas relacionadas en bloques con una sola autorización y una revisión al final. Mantener las explicaciones breves y didácticas.

## Experiencia de edición acordada

En Admin, «Leer capítulo» → «Editar bloques» abre los controles junto a cada bloque. CKEditor 4.17.1 se reutiliza en local para texto, epígrafes y tablas. Django valida el formato en el servidor al guardar y al leer. Antes de desplegar, elegir una versión con soporte de seguridad y repetir las pruebas de conservación del contenido.

### Ejemplo de una sesión en Django Admin

1. Abrir el capítulo «Relajación magnética» y escribir la introducción con CKEditor.
2. Pulsar «Añadir bloque», elegir «Experimento» y seleccionar «Relajación T1 y T2» por su nombre. El selector solo ofrecerá experimentos registrados. Si solo existe uno, proponerlo por defecto.
3. Colocarlo entre dos explicaciones. Al principio bastará un campo de orden con posiciones espaciadas. Con textos en 10 y 30, el experimento irá en 20.
4. Previsualizar, guardar y publicar. Volver a abrir el capítulo para comprobar que se mantiene el orden.

**Criterio de aceptación.** El administrador puede mover, quitar o reutilizar el experimento sin escribir HTML, JavaScript, rutas ni identificadores. Quitar el bloque de un capítulo conserva el simulador en el laboratorio y en los demás capítulos. Si falta un módulo o el experimento es un borrador, mostrar el problema al editor y evitar su publicación accidental.

## Decisiones de arquitectura

- **Integración.** Aplicación Django `FISICARM`, rutas bajo `/fisica-rm/` y plantillas en `FISICARM/templates/fisicarm/`. Heredar de `base_nav_footer.html`. Conservar `RM.fisicarm`, sus registros y las direcciones `/rm/fisica/<post_id>/`.
- **Contenido.** `Capitulo` ordena los temas y controla su publicación. `BloqueContenido` guarda la posición y el tipo de cada pieza. Cuando el tipo sea experimento, el bloque relacionará el capítulo con un `Experimento` reutilizable. Las referencias bibliográficas tendrán identidad propia. Validar los campos según el tipo de bloque.
- **Seguridad.** Sanear en el servidor el texto enriquecido, validar imágenes y enlaces y mantener la autenticación OTP del administrador. Las claves de experimentos se resolverán mediante un registro cerrado en código. Nunca ejecutar instrucciones ni importar rutas libres procedentes del editor o de un paquete.
- **Simulación.** Funciones puras en `static/fisicarm/js/fisica/`. Controles y gráficos en `static/fisicarm/js/experimentos/`. Usar JavaScript nativo y SVG para las dos curvas iniciales. Cargar cada módulo cuando se necesite y mantener independiente el estado de cada instancia.
- **Ciencia.** Usar el apartado 3 del Word como referencia para la relajación. Registrar por separado texto original, propuesta, motivos, fuentes y decisión del autor antes de modificar afirmaciones científicas. Empezar con datos e imágenes sintéticos. Distinguir T2 intrínseco de T2*.
- **Persistencia.** Git guarda código, pruebas, documentación y migraciones. La base de datos guarda contenido y relaciones con UUID estables. Las figuras de borrador se guardan en `MediaPrivada/fisicarm/<uuid del capítulo>/`, fuera de la ruta pública de imágenes. Respaldar y trasladar esos archivos junto con los datos editoriales. Mantener fuera de Git las bases, multimedia, secretos y paquetes editoriales.
- **Alcance.** Quedan fuera la física aplicada a IA y el resonador virtual integral. Justificar cualquier dependencia nueva antes de incorporarla.

## Fases y comprobaciones

**Estado a 9 de diciembre de 2026.** El autor ha aprobado las 33 actividades del catálogo, la fase 6 completa y las comprobaciones locales 7.1 y 7.2. La relajación inicial se cuenta aparte. Quedan la elección de editor y licencia, la actualización de Django, la revisión 7.3 y la decisión de despliegue.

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
- [ ] 7.3 Con autorización, revisar Azure, Nginx, Gunicorn, permisos, copias y recuperación. Presentar resultados antes de plantear un despliegue.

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

- [ ] Por decisión del autor, conservar CKEditor 4.17.1 únicamente en el entorno local de Física RM. La opción `FISICARM_CKEDITOR_LOCAL` se activa en `Webb.settings_local` y se hereda en pruebas. En su ausencia se edita el código del bloque en un área de texto con validación del servidor. Las otras ocho aplicaciones que importan CKEditor conservan sus widgets. Elegir una versión con soporte, acordar la licencia y comprobar los artículos existentes. Véanse el [fin del soporte estándar de CKEditor 4](https://ckeditor.com/ckeditor-4/) y las [opciones de licencia de CKEditor 5](https://ckeditor.com/docs/ckeditor5/latest/getting-started/licensing/license-key-and-activation.html).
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

**Pendiente para 7.3.** Confirmar la versión real de PostgreSQL, los ajustes efectivos de Django y la ruta servida por Nginx, incluidos los tipos MIME de JavaScript. En [la configuración base](Webb/settings.py), `STATIC_ROOT` apunta a `static/`, que contiene archivos originales del repositorio. El ensayo usa esa carpeta como fuente y recoge los archivos en otra carpeta vacía. Evitar `collectstatic --clear` sobre los originales. No se ha comprobado el servicio HTTP de la VM ni se ha modificado su configuración.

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
