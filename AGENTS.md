# RadiologyModels · Guía de trabajo

RadiologyModels es una web Django de radiología y formación médica. El objetivo de cada cambio es que el propietario pueda entenderlo, comprobarlo y mantenerlo. Esta guía se aplica al repositorio cuya raíz contiene `manage.py`. Las rutas se expresan desde esa raíz.

## 1. Antes de cada bloque de trabajo

1. Leer [PLANS.md](PLANS.md) para localizar la subtarea y [CHANGELOG.md](CHANGELOG.md) para saber qué se hizo. Distinguir las propuestas de las funciones ya implementadas.
2. Comprobar la raíz, la rama y los cambios locales con `git rev-parse --show-toplevel` y `git status --short --branch`. Para Física RM, trabajar en `FISICA_RM`. Conservar los cambios previos del propietario.
3. Explicar en español qué aprenderemos, qué archivos se crearán o modificarán, qué responsabilidad tiene cada uno y cómo se comprobará el resultado. Explicar las alternativas cuando afecten a la decisión y advertir de efectos sobre otras aplicaciones.
4. Agrupar subtareas relacionadas que produzcan un resultado verificable y pedir una sola autorización para el conjunto. Si ya se autorizó, completar todos sus pasos y comprobaciones. Consultar antes de ampliar el alcance.
5. Mantener el enfoque didáctico con explicaciones breves. Dar por conocidos los conceptos informáticos básicos y centrarse en las decisiones, el código relevante y la forma de comprobarlo.

## 2. Durante la implementación

- Dividir el trabajo en cambios pequeños que se puedan revisar por separado. Preferir nombres descriptivos, las convenciones del proyecto y la solución más sencilla que cubra la necesidad actual.
- Comentar en español las decisiones que no resulten evidentes al leer el código en VS Code. Explicar por qué se aplica una validación, cómo funciona un algoritmo o qué supuesto físico representa una operación. Evitar comentarios que solo repitan la instrucción.
- Usar docstrings en Python y JSDoc en JavaScript cuando ayuden a entender entradas, resultados, errores o efectos secundarios. En funciones científicas, documentar siempre magnitudes, unidades, dominio, condiciones iniciales, hipótesis y límites. Actualizar los comentarios junto con el código.
- Justificar previamente cualquier dependencia o servicio nuevo. Evitar actualizaciones ajenas a la subtarea.

## 3. Al cerrar cada bloque de trabajo

1. Enumerar los archivos afectados, mostrar los fragmentos relevantes y explicar cómo circulan los datos entre los componentes. Revisar también los archivos nuevos que aún no muestra `git diff`.
2. Indicar los comandos ejecutados, su finalidad y los resultados reales. Explicar qué quedó sin comprobar y por qué. Dar pasos de verificación manual con el resultado esperado.
3. Actualizar las casillas correspondientes de [PLANS.md](PLANS.md) y registrar los cambios relevantes en [CHANGELOG.md](CHANGELOG.md). Anotar las mejoras fuera de alcance como propuestas pendientes.
4. Detenerse para revisar el resultado y resolver dudas. Proponer juntas las subtareas del siguiente bloque y esperar su autorización.

## 4. Git, datos y producción

- Revisar los archivos que se van a incluir. No ejecutar commits, push, merge, rebase ni operaciones destructivas sin autorización expresa. La autorización de un commit local no incluye publicarlo ni integrarlo en `main`.
- Versionar el código, las pruebas, la documentación y las migraciones de Django junto a los cambios de modelo. Mantener fuera de Git las bases de datos, `.local/`, `Media/`, los entornos virtuales, los secretos, los archivos `.env` con valores reales y los paquetes de transferencia.
- Usar datos e imágenes sintéticos. No incorporar información identificable de pacientes. No modificar credenciales ni infraestructura de Azure. No cambiar la configuración de producción, ejecutar migraciones en producción ni desplegar sin autorización específica.
- Transferir únicamente los contenidos seleccionados de Física RM. Conservar UUID estables, comprobar conflictos antes de escribir y prever cómo recuperar tanto los registros como los archivos. Nunca sustituir la base de producción por la local.

## 5. Criterios para Física RM

- Mantener la aplicación `FISICARM` independiente. Conservar `RM.fisicarm`, sus rutas, el resto de aplicaciones, la estética y la autenticación OTP del administrador. Permitir acceso público al contenido publicado y proteger borradores y vistas previas.
- Priorizar CKEditor para el texto enriquecido. Revisar la versión y el saneamiento del HTML en el servidor antes de integrarlo. El administrador debe poder elegir un experimento por nombre y situarlo entre dos textos sin introducir código.
- Compartir el simulador entre capítulo y laboratorio. Resolver únicamente claves de módulos registradas en código. No ejecutar JavaScript ni aceptar rutas de módulos aportadas por el editor o por una importación.
- Separar funciones físicas puras de controles y gráficos. Calcular en el navegador, cargar recursos solo donde hagan falta y evitar peticiones al ajustar parámetros. El primer experimento se limita a la relajación T1 y T2.
- Usar el Word de física de RM como referencia editorial. Si no está disponible, identificar qué parte no se puede cotejar. Antes de cambiar una afirmación científica, presentar el original, la propuesta, la justificación y las fuentes para revisión del autor. Registrar su decisión.
- Dejar fuera de esta primera etapa la física aplicada a IA y el resonador virtual integral.

## 6. Validación proporcional al cambio

| Cambio | Comprobación mínima pertinente |
|---|---|
| Documentación | Revisar enlaces, coherencia entre instrucciones, tareas y registro, y estado de Git. |
| Django y modelos | Usar `Webb.settings_test` para comprobaciones y pruebas aisladas. Revisar migraciones y posibles regresiones. Ver los comandos en [PLANS.md](PLANS.md). |
| Edición y navegación | Probar permisos, borradores, orden de bloques, acceso anónimo, rutas anteriores, teclado y vistas móvil y de escritorio. |
| Simulación | Probar funciones con valores de referencia, tolerancias y entradas inválidas. Verificar la misma interacción en capítulo y laboratorio y observar la actividad de red. |
| Transferencia | Probar la vista previa sin escrituras, conflictos, reimportación, recuperación ante fallos y conservación de las demás aplicaciones en entornos aislados. |

Una prueba local solo acredita lo que se ha comprobado en ese entorno. Distinguir las pruebas de software de la revisión científica y de la validación en producción.
