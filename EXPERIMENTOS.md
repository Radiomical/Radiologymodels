# Laboratorio de Física RM · Catálogo de experimentos

**Decisión propuesta para la siguiente iteración** — Empezar por **E01, Eco de espín y T2\***. El lector acaba de explorar la relajación intrínseca en el capítulo 3. Puede conservar T2 y cambiar solo la dispersión de frecuencias para observar qué recupera el pulso de 180°. La misma ficha serviría en el capítulo 8.

El catálogo reúne **33 propuestas pendientes**. El simulador de relajación T1 y T2 ya funciona y queda fuera del recuento. El orden, los controles y las pruebas son propuestas de diseño para revisar con el autor. Ninguna fila implica que se haya programado o publicado un experimento.

## Cómo elegir

| Si se quiere priorizar… | Empezar por | Motivo |
|---|---|---|
| Continuidad con T1 y T2 | E01 · Eco de espín y T2\* | Permite comparar el desfase estático y la pérdida intrínseca en el mismo ejemplo. |
| Un primer paso hacia espectroscopia | E02 · De la señal al espectro | Recupera la propuesta inicial del itinerario de estudio y prepara E25 y E33. |
| Una mejora de menor dificultad | E03 · Inversión y punto de anulación | Reutiliza el control temporal y añade una condición inicial distinta y señal con signo. |

**Origen.** Se agruparon ejemplos repetidos y se separaron actividades con objetivos distintos. En 27 casos se identificó un simulador, una demostración o una propuesta explícita. Los seis marcados con **†** convierten una explicación o figura en una actividad nueva. La selección procede de los fragmentos disponibles de ocho chats del proyecto CEREBRO-FÍSICA. Algunas respuestas estaban recortadas. Las referencias privadas se conservan fuera del repositorio.

**Lectura de las tablas.** El primer número identifica el capítulo principal. La flecha indica otro punto de uso y § identifica un epígrafe del Word. El capítulo 15 reúne los epígrafes 15 a 34. El apartado 10.2 pertenece al capítulo 10.

- **Utilidad alta** para una distinción fundamental, una dificultad que reaparece o un recurso reutilizable. **Media** para una extensión más específica.
- **Dificultad baja** para una relación directa o una gráfica sencilla, **media** para varias representaciones sincronizadas, señales complejas o ajustes simples y **alta** para modelos de varias etapas o validación especializada.
- La prioridad indica la secuencia de desarrollo sugerida. La dificultad se refiere a implementar y comprobar el alcance descrito. El orden no equivale a una estimación de horas.

## Primera entrega propuesta

1. **E01 · Eco de espín.** Mostrar un conjunto pequeño de vectores en el sistema rotatorio y su suma. Ofrecer tres instantes con pausa, justo antes del pulso, justo después y en el eco. Añadir un control de dispersión y un selector de TE en ms. El pulso ideal se aplica en TE/2. En la primera versión se mantienen los desfases estáticos y se excluyen difusión, movimiento e imperfecciones de RF. Con dispersión nula, verificar la envolvente existente. Con dispersión no nula, comprobar la suma en TE frente a exp(−TE/T2) normalizada. No imponer una exponencial T2* a cualquier distribución de frecuencias.
2. **E02 · De la señal al espectro.** Empezar con un tono complejo sin ruido. Relacionar las componentes real e imaginaria con la magnitud y la fase del espectro. Indicar intervalo de muestreo, duración y eje de frecuencia en Hz. Añadir una segunda frecuencia y ruido reproducible después de verificar el caso simple. Para hacer visible un desfase constante, mostrar también la fase y comprobar que la magnitud permanece igual.
3. **E03 · Inversión.** Comparar dos curvas con T1 sintéticos y marcar el instante de excitación. A partir de una inversión ideal desde el equilibrio, contrastar el cruce por cero con TI = T1 · ln(2). Mostrar el signo antes de aplicar el valor absoluto. Mantener STIR y FLAIR como ejemplos docentes sin prescribir tiempos clínicos.

## Catálogo por prioridad

### P1 · Fundamentos y continuidad

| Experimento | Capítulo y ubicación | Utilidad | Dificultad | Qué se manipula y qué se observa |
|---|---|---|---|---|
| **E01** · Eco de espín y T2\* | 3 · T2\* → 8 · Eco de espín | Alta | Media | Cambiar TE y la dispersión de frecuencias. Seguir los vectores antes y después del pulso de 180° y comparar la señal libre con el eco. |
| **E02** · De la señal al espectro | 2 · Detección → 14 · Espectroscopia | Alta | Media | Variar frecuencia, fase, decaimiento y ruido de una señal compleja. Ver juntos el decaimiento libre de inducción (FID) y su espectro. |
| **E03** · Inversión y punto de anulación | 9 · STIR y FLAIR → 6 · TI | Alta | Baja | Mover TI sobre curvas de recuperación de dos tejidos sintéticos. Alternar señal con signo y magnitud. |
| **E04** · Pulso de RF y nutación | 2 · Pulso de radiofrecuencia | Alta | Baja | Ajustar amplitud B₁ y duración de un pulso rectangular en resonancia. Ver la inclinación y las componentes del vector. |
| **E05** · Contraste con TR y TE | 7 · Contraste → 15 §15 · Señal | Alta | Baja | Cambiar TR y TE en dos tejidos sintéticos. Mostrar señal absoluta, diferencia y dos parches con ventana fija. |
| **E06** · Gradiente, frecuencia y fase | 4 · Codificación de fase → 5 · Espacio k | Alta | Media | Cambiar amplitud, duración y espera en tres posiciones. Mostrar frecuencia instantánea, fase acumulada y área de gradiente. |
| **E07** · Frecuencias espaciales y reconstrucción | 5 · Espacio k | Alta | Media | Mover una máscara central o periférica sobre el espacio k de un patrón sintético y observar su reconstrucción. |
| **E08** · Difusión, valor b y ADC | 10 · DWI, b y ADC | Alta | Media | Variar G, δ y Δ en un par de gradientes rectangulares. Enlazar el valor b con la atenuación de dos tejidos y el ajuste de ADC. |

### P2 · Ampliación por capítulos

| Experimento | Capítulo y ubicación | Utilidad | Dificultad | Qué se manipula y qué se observa |
|---|---|---|---|---|
| **E09** · Precesión y referencia rotatoria † | 1 · Precesión, frecuencia y fase → 2 | Alta | Baja | Variar B₀ y la frecuencia de referencia. Comparar el mismo vector en el laboratorio y en el sistema rotatorio. |
| **E10** · Selección de corte † | 4 · Selección de corte | Alta | Baja | Desplazar la banda de RF y modificar su anchura y el gradiente de selección. Dibujar los límites del corte. |
| **E11** · Resolución y muestreo | 4 · Cálculo del equipo → 15 §17 | Alta | Media | Modificar campo de visión, matriz, gradiente y duración de lectura. Contrastar tamaño de píxel adquirido e interpolado. |
| **E12** · Adquisición cartesiana 2D y 3D | 5 · Pulsos y 3D → 6 · Tiempo | Alta | Media | Avanzar línea a línea en la matriz de 260 × 260 del Word y pasar a un volumen. Cambiar TR, fases y particiones y seguir el tiempo estimado. |
| **E13** · Un píxel por Fourier inversa | 5 · Reconstrucción | Media | Media | Elegir un píxel y seguir las contribuciones complejas de las muestras de una matriz pequeña. |
| **E14** · Tren de ecos y TE efectivo | 8 · Turbo spin echo → 6 | Alta | Media | Cambiar el factor turbo, el espaciado y el eco que llena el centro de k. Seguir las líneas y comparar la pérdida de detalle en una imagen sintética. |
| **E15** · Formación del eco de gradiente | 8 · Eco de gradiente → 4 | Alta | Media | Ajustar el lóbulo previo y el de lectura. Marcar el retorno al centro de k y el desfase residual. |
| **E16** · Ángulo de Ernst y estado estacionario | 8 · GRE con destrucción de coherencia | Alta | Media | Variar ángulo, TR y T1. Superponer el primer pulso, pulsos sucesivos y la señal estacionaria. |
| **E17** · Saturación espectral de grasa | 9 · CHESS, SPIR y SPAIR | Alta | Media | Mover la banda de saturación frente a dos picos y variar el desplazamiento local de B₀. Explorar la recuperación antes de la lectura. |
| **E18** · Agua y grasa en fase y oposición † | 9 · Dixon y fase opuesta | Alta | Media | Cambiar TE y proporción de las dos componentes. Seguir la suma vectorial y la magnitud de la señal. |
| **E19** · Dispersión de fase intravóxel | 10 · Gradientes de difusión → 3 | Alta | Media | Variar el desplazamiento entre dos lóbulos y observar las fases y la suma de vectores. |
| **E20** · Dirección de difusión y tensor † | 10 · DTI | Alta | Media | Rotar la dirección del gradiente frente a un tensor conocido y comparar la señal con su elipsoide. |
| **E21** · Campo local y fase | 11 · Susceptibilidad → 3 | Alta | Baja | Variar ΔB y TE. Comparar un desplazamiento uniforme con una distribución dentro del vóxel. |
| **E22** · Flujo, volumen y tránsito | 12 · Perfusión | Media | Baja | Ajustar flujo y volumen positivos y visualizar el tiempo medio de tránsito con unidades explícitas. |
| **E23** · Ajuste de T1 por inversión | 13 · T1 mapping → 9 | Alta | Media | Comparar medidas sintéticas a varios TI con una curva candidata. Mostrar residuos y alternar signo y magnitud. |
| **E24** · Ajuste de T2 multieco | 13 · T2 mapping → 15 §34 | Alta | Media | Modificar el T2 candidato, comparar ecos a distintos TE y representar el error cuadrático. Mantener la amplitud conocida al principio. |
| **E25** · Señal espectroscópica y volumen parcial † | 14 · Espectroscopia → 15 §23 | Alta | Media | Desplazar un vóxel sobre dos regiones sintéticas. Superponer el espectro y las contribuciones de cada región. |

### P3 · Modelos especializados

| Experimento | Capítulo y ubicación | Utilidad | Dificultad | Qué se manipula y qué se observa |
|---|---|---|---|---|
| **E26** · Ecos estimulados y vías de coherencia | 8 · TSE y secuencias volumétricas | Media | Alta | Comparar pulsos de refocalización ideales y variables. Representar las vías longitudinales y transversales con un modelo EPG. |
| **E27** · Curtosis en difusión | 10 · §10.2 | Media | Media | Variar difusividad, curtosis y rango de b. Comparar las señales gaussiana y DKI con un aviso sobre el dominio de la aproximación. |
| **E28** · Dos componentes de IVIM | 10 · §10.2 | Media | Media | Ajustar fracción rápida, difusión y pseudodifusión. Separar la curva total de ambas contribuciones. |
| **E29** · Susceptibilidad y tamaño aparente | 11 · SWI y efecto blooming | Media | Alta | Variar TE en una fuente sintética de tamaño fijo. Mostrar campo, fase y extensión de la pérdida de señal. |
| **E30** · Bolo de DSC y ΔR2\* | 12 · DSC | Alta | Media | Cambiar TE y la forma de un bolo simulado. Comparar señal, curva de ΔR2* y área bajo la curva. |
| **E31** · Entrada arterial y curva tisular † | 12 · Perfusión | Media | Alta | Variar retraso y dispersión del bolo. Mostrar entrada arterial, función residuo y curva tisular antes de invertir el problema. |
| **E32** · T1 por ángulo variable | 13 · T1 mapping → 8 | Media | Alta | Elegir ángulos de adquisición y explorar el sesgo producido por B₁ en una serie GRE sintética. |
| **E33** · Deriva espectral y corrección | 14 · Procesado espectroscópico | Alta | Alta | Introducir desplazamientos de frecuencia y fase en varias señales complejas. Comparar el promedio antes y después de alinearlas. |

## Comprobaciones propuestas por experimento

Estas pruebas sirven para detectar errores al implementar cada actividad. La revisión de ecuaciones, unidades, límites y supuestos con el autor precede a la publicación.

| ID | Resultado que se debe comprobar |
|---|---|
| E01 | Sin dispersión estática, ambas envolventes coinciden. El eco conserva la pérdida por T2. |
| E02 | Con ruido nulo, desplazar un tono un número entero de intervalos de frecuencia debe desplazar su pico lo mismo. |
| E03 | Con inversión ideal y recuperación completa, el cruce por cero ocurre en TI = T1 · ln(2). |
| E04 | En el modelo ideal, duplicar B₁ y dividir la duración por dos conserva el giro. |
| E05 | Con parámetros tisulares idénticos el contraste debe ser cero. Separar intensidad de contraste. |
| E06 | Al apagar el gradiente se conserva la fase relativa ideal. Un área opuesta deshace la fase de espines estacionarios. |
| E07 | Conservar todas las muestras debe reproducir el patrón. Comparar filtros con la misma escala de visualización. |
| E08 | Con b = 0 se recupera la señal basal. Sin ruido, el ajuste monoexponencial debe recuperar el ADC introducido. |
| E09 | Ajustar la referencia a la frecuencia de precesión debe anular el giro relativo ideal. |
| E10 | Con gradiente no nulo y fijo, duplicar la banda duplica el espesor ideal. |
| E11 | Con campo de visión fijo, duplicar el número de muestras adquiridas reduce a la mitad el paso nominal. Distinguir resolución efectiva. |
| E12 | Con una línea por TR y sin aceleración, duplicar las particiones duplica el tiempo de la adquisición 3D ideal. |
| E13 | Con solo la componente central, la imagen reconstruida es uniforme. |
| E14 | En el esquema cartesiano lineal propuesto, identificar el instante de la línea central. Con factor uno se adquiere una línea por tren. |
| E15 | Con momentos opuestos de igual área se cancela la contribución del gradiente para espines estacionarios. Mantener el desfase estático. |
| E16 | En el modelo ideal con spoiling completo, contrastar el máximo numérico con arccos(exp(−TR/T1)). |
| E17 | Desplazar juntos banda y picos conserva su solapamiento. Etiquetar la banda como esquema didáctico. |
| E18 | Dos componentes iguales en oposición se cancelan en el modelo ideal de dos picos. |
| E19 | Con fase común se conserva la magnitud. Distribuir las fases uniformemente reduce la suma. |
| E20 | En un tensor isotrópico la señal debe ser independiente de la dirección para b fijo. |
| E21 | Sin dispersión ni relajación, una rotación común cambia la fase y conserva la magnitud. |
| E22 | A volumen fijo, doblar el flujo divide el tiempo por dos. Comprobar la conversión de minutos a segundos. |
| E23 | Con valores exactos y el modelo generador, el error debe anularse. Hacer visible la pérdida del signo. |
| E24 | Con datos monoexponenciales sin ruido, el mínimo coincide con el T2 generador. Excluir el entrenamiento de redes. |
| E25 | Con una sola región cubierta se recupera su espectro. Con amplitud lineal, contrastar con la mezcla ponderada. |
| E26 | Contrastar el tren ideal con una solución de referencia antes de explorar ángulos variables. |
| E27 | Con curtosis cero debe recuperarse el modelo monoexponencial. Evitar extrapolar la expansión truncada. |
| E28 | Con fracción rápida cero queda una sola exponencial. Distinguir fracción de señal y volumen vascular. |
| E29 | Mantener fija la geometría verdadera y la escala de imagen. Validar por separado el modelo de campo. |
| E30 | Sin bolo, ΔR2\* debe ser cero. Exigir señal positiva y excluir fuga. El área por sí sola no determina un volumen absoluto. |
| E31 | Una entrada impulsiva ideal reproduce la respuesta escalada. Ensayar ruido solo después de comprobar el caso directo. |
| E32 | Con B₁ ideal y sin ruido, el ajuste debe recuperar el T1 generador para ángulos distintos y adecuados. |
| E33 | Sin ruido y con desplazamientos conocidos, la corrección inversa debe recuperar la señal de referencia. |

## Reutilización y límites

- Mantener la ficha única de `Experimento`, el registro cerrado de módulos y la inserción por nombre desde Admin. Validar en el laboratorio y en el capítulo, también con dos instancias independientes, controles de teclado, móvil y sin peticiones al ajustar parámetros.
- Aprovechar cálculos compartidos donde proceda. E06 prepara E07 y E15. E08 precede a E27 y E28. E03 facilita E23. E16 prepara E32. E02 precede a E25 y E33.
- Trabajar con señales, imágenes y tejidos sintéticos. Quedan fuera de esta selección los desarrollos de IA, la planificación terapéutica, la simulación integral del equipo y la interpretación diagnóstica.
- La prioridad del catálogo puede revisarse sin cambiar el orden del Word ni las tareas de transferencia y validación de [PLANS.md](PLANS.md).
