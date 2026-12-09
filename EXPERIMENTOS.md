# Laboratorio de Física RM · Catálogo de experimentos

El autor ha aprobado **E01, Eco de espín y T2\***. Está disponible en el laboratorio local y en los borradores 3 y 8. Tras explorar la relajación intrínseca, el lector puede mantener T2 y cambiar solo la dispersión para observar qué recupera el pulso de 180°.

El autor ha revisado y aprobado las **33 actividades** del catálogo en local. Con el simulador inicial de relajación T1 y T2, el laboratorio local reúne 34 fichas.

## Guía de revisión de E22–E33

Abre cada ruta bajo `/fisica-rm/laboratorio/`. La segunda columna identifica el único bloque añadido en el capítulo principal. Pulsa «Reiniciar» antes de cada prueba.

| Ficha y ruta | Capítulo · orden | Prueba | Resultado esperado |
|---|---|---|---|
| E22 · `flujo-volumen-transito/` | 12 · 25 | Subir el flujo de 50 a 100 sin cambiar el volumen. | El tránsito baja de 4,8 a 2,4 s. |
| E23 · `ajuste-t1/` | 13 · 155 | Buscar el mínimo sin perturbación y alternar signo y magnitud. | T1 vale 1000 ms. La magnitud pliega la rama negativa. |
| E24 · `ajuste-t2/` | 13 · 295 | Buscar el mínimo y ver los residuos con los datos iniciales. | T2 vale 80 ms y los once residuos son nulos. |
| E25 · `volumen-parcial/` | 14 · 1145 | Centrar el vóxel sobre la frontera entre regiones. | Las fracciones pasan de 70/30 a 50/50. |
| E26 · `ecos-estimulados/` | 8 · 435 | Elegir todos los pulsos a 180° y observar el eco 4. | A 40 ms queda un 60,7 % de señal. Comparar después con el tren variable. |
| E27 · `curtosis/` | 10 · 985 | Reducir la curtosis a cero. | La aproximación coincide con la exponencial gaussiana. |
| E28 · `ivim/` | 10 · 1045 | Anular la fracción rápida. | Solo queda la componente lenta. |
| E29 · `blooming/` | 11 · 415 | Cambiar de TE corto a largo e invertir la susceptibilidad. | El área oscura pasa de 30 a 42 mm². Invertir el signo conserva la magnitud. |
| E30 · `bolo-dsc/` | 12 · 95 | Comparar TE de 15 y 60 ms con el mismo bolo. | Cambia la caída de señal y se conserva el área de ΔR2\*. |
| E31 · `entrada-arterial/` | 12 · 105 | Aumentar el retraso sin cambiar la dispersión. | El pico tisular llega más tarde y el tiempo medio de tránsito se mantiene. |
| E32 · `t1-angulo-variable/` | 13 · 235 | Corregir B₁ y después igualar los ángulos. | Se recuperan 1000 ms. Con ángulos iguales no hay ajuste. |
| E33 · `deriva-espectral/` | 14 · 1325 | Elegir «Desfase y deriva» y luego «Alinear ambas». | El espectro recupera la referencia y el error RMS se redondea a cero. |

Los ajustes de T1 y T2 recorren una cuadrícula con amplitud conocida. El tren EPG conserva órdenes de −32 a +32 y muestra de −8 a +8. Se contrastaron sus 16 ecos con la rotación directa de 256 vectores. La curva de curtosis se interrumpe antes de mostrar un crecimiento artificial. El área oscura de la esfera depende del umbral elegido y del muestreo.

En perfusión se simula el paso de un bolo sin fuga. E31 calcula la curva tisular por convolución directa. E32 usa el factor de transmisión conocido y E33 aplica los desplazamientos inversos antes de promediar. Son ejercicios con datos sintéticos.

Para contrastar los modelos se consultaron referencias sobre [EPG](https://pmc.ncbi.nlm.nih.gov/articles/PMC8817832/), [campo de una esfera](https://cds.ismrm.org/protected/04MProceedings/PDFfiles/002224.pdf), [curtosis](https://pmc.ncbi.nlm.nih.gov/articles/PMC5366286/), [perfusión](https://pmc.ncbi.nlm.nih.gov/articles/PMC6538021/), [ángulo variable](https://osipi.github.io/DCE-DSC-MRI_CodeCollection/notebooks/VariableFlipAngle/) y [alineación espectral](https://pmc.ncbi.nlm.nih.gov/articles/PMC7887137/).

## Guía de revisión de E12–E21

Cada ficha se abre en el laboratorio bajo `/fisica-rm/laboratorio/` y tiene un único vínculo local en su capítulo principal. El orden de los bloques se indica para facilitar su localización en Admin. Los controles «Reiniciar» restauran los valores de partida.

| Actividad y ruta | Capítulo · orden local | Qué probar | Resultado esperado |
|---|---|---|---|
| E12 · `adquisicion-cartesiana/` | 5 · 435 | Comparar 260 fases y 160 particiones con un corte 2D a TR de 6 ms. | 41 600 repeticiones y 249,6 s en 3D frente a 260 y 1,56 s en 2D. |
| E13 · `pixel-fourier/` | 5 · 315 | Seleccionar solo el centro y cambiar de píxel. Terminar la suma. | El centro aporta la misma media en todos los puntos. Los 64 términos recuperan el valor real del píxel. |
| E14 · `tren-ecos/` | 8 · 235 | Comparar un eco con un tren de 16. Mover el eco central. | Con factor 1 las reconstrucciones coinciden. El TE efectivo sigue al eco que contiene ky = 0. |
| E15 · `eco-gradiente/` | 8 · 875 | Centrar el eco y luego reducir el área de lectura. | Con los valores iniciales se cruza k = 0 a los 4 ms y quedan 72° por la frecuencia común. Con área insuficiente desaparece el cruce. |
| E16 · `angulo-ernst/` | 8 · 985 | Usar Ernst, comparar el primer pulso y el límite y modificar TR. | Con TR de 20 ms y T1 de 900 ms, el máximo estacionario se sitúa cerca de 12,03°. |
| E17 · `saturacion-grasa/` | 9 · 235 | Desplazar los picos, centrar la banda en grasa y aumentar la espera. | Desplazar la banda junto con los picos restablece la selección. La magnetización se recupera con T1. |
| E18 · `agua-grasa/` | 9 · 455 | Seleccionar partes iguales en oposición a 1,5 y 3 T. | La señal se anula y el primer TE de oposición pasa de unos 2,24 a 1,12 ms. |
| E19 · `dispersion-fase/` | 10 · 165 | Comparar traslación común y fases uniformes. | La primera conserva el módulo. Nueve fases separadas por 40° anulan la media. |
| E20 · `tensor-difusion/` | 10 · 535 | Rotar el gradiente y repetir con un tensor isotrópico. | En isotropía la FA es cero y la señal es independiente del ángulo. |
| E21 · `campo-local/` | 11 · 335 | Elegir campo uniforme de 1 µT y TE de 20 ms. Añadir dispersión. | La fase central de 306,576° se observa como −53,424°. La dispersión reduce la magnitud en el ejemplo inicial. |

Se cotejaron los apartados 5, 8, 9, 10 y 11 del Word con los intercambios disponibles sobre RF, gradientes, supresión grasa y difusión. Los ejemplos son sintéticos. E14 utiliza segmentos de líneas con orden cíclico, E17 una banda rectangular y E20 la sección meridiana de un tensor de revolución. Los detalles y los límites aparecen en cada panel.

Referencias complementarias sobre [TE efectivo](https://mriquestions.com/uploads/3/4/5/7/34572113/10.1148.rg.e24.pdf#page=4), [GRE con spoiling](https://amslaurea.unibo.it/id/eprint/12251/1/Gubellini_Tesi.pdf#page=20), [desplazamiento químico](https://pmc.ncbi.nlm.nih.gov/articles/PMC4613875/) y [representación del tensor](https://afni.nimh.nih.gov/pub/dist/edu/data/CD.expanded/afni_handouts/FATCAT_01_background_dti.pdf#page=19).

## Guía de revisión de E02–E11

El autor eligió asociar cada actividad nueva únicamente a su capítulo principal. Las demás ubicaciones de las tablas son opciones futuras. Para abrir una actividad desde el laboratorio, añadir su ruta a `/fisica-rm/laboratorio/`. En el administrador, usar «Probar en el capítulo» para verla en contexto.

| Actividad y ruta | Capítulo · orden local | Qué probar | Qué observar |
|---|---|---|---|
| E02 · `senal-espectro/` | 2 · 175 | Aislar A y cambiar su fase. Probar «Picos próximos» y «Cancelar tonos». | La magnitud del tono aislado se conserva. Al cancelarse los dos tonos, la fase queda indefinida. |
| E03 · `inversion-ti/` | 9 · 185 | Anular A y luego B. Alternar signo y magnitud. | Los cruces iniciales están en 207,94 y 2426,02 ms. |
| E04 · `pulso-rf/` | 2 · 115 | Comparar el pulso de 90° con el de doble amplitud y mitad de duración. | Igual área e igual orientación final. |
| E05 · `contraste-tr-te/` | 7 · 65 | Comparar TR y TE cortos con ambos largos. Igualar los tejidos. | El brillo relativo se invierte y la diferencia se anula al igualar los tejidos. |
| E06 · `gradiente-fase/` | 4 · 375 | Pasar del pulso a la espera y compensar. | En espera desaparece el desplazamiento de frecuencia. Al compensar se anula la fase acumulada. |
| E07 · `espacio-k/` | 5 · 365 | Elegir franjas cruzadas y conservar el centro con radios 0, 4 y 16. | Primero queda la media, luego una dirección y al final ambas. Con todos los datos el error es prácticamente cero. |
| E08 · `difusion-adc/` | 10 · 275 | Duplicar G y volver a b = 0. | b se cuadruplica. En b = 0 se recupera S₀ y falta otra medida para el ajuste. |
| E09 · `precesion/` | 1 · 135 | Seguir a Larmor y reproducir. Aumentar la referencia. | A 1,5 T la referencia de 63,87 MHz anula el giro relativo. Al superarla cambia el sentido. |
| E10 · `seleccion-corte/` | 4 · 345 | Pasar de 2 a 4 kHz e invertir la polaridad. | La banda doble duplica el espesor. La polaridad invierte el centro con el mismo espesor. |
| E11 · `resolucion-muestreo/` | 4 · 1065 | Mostrar aliasing, cambiar la interpolación y adquirir 128 muestras. | Las 24 franjas aparecen como 8 con 32 muestras. Al adquirir 128 se distinguen las 24. |

Las señales, los tejidos y los patrones son sintéticos. Cada práctica incluye su modelo y sus límites. Las pruebas numéricas comprueban estas idealizaciones. Los parámetros no son protocolos de adquisición clínica.

Como apoyo al Word, se consultaron los [apuntes de UC San Diego sobre RF y selección de corte](https://fmri.ucsd.edu/ttliu/be280a_08/BE280A08_mri5.pdf), la [expresión de Stejskal–Tanner para gradientes rectangulares](https://cds.ismrm.org/ismrm-2002/PDF4/1166.PDF) y las [relaciones de muestreo cartesiano y campo de visión](https://ediss.uni-goettingen.de/bitstream/11858/00-1735-0000-0028-8763-3/1/2016_ztan_diss.pdf#page=22).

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

## Primeras actividades

1. **E01 · Eco de espín.** El modelo aprobado parte de nueve grupos equiponderados tras 90°, con frecuencias estáticas equiespaciadas entre −8 y +8 Hz. TE comienza en 80 ms y T2 en 100 ms. Los controles permiten variar TE (20–160 ms), T2 (30–200 ms) y la semiamplitud de frecuencias (0–20 Hz). El pulso ideal sobre x en TE/2 refleja las fases y mantiene las frecuencias. Se excluyen difusión, movimiento e imperfecciones de RF. La señal es el módulo de la media vectorial. En TE vale exp(−TE/T2) con pulso. Sin dispersión ambas curvas coinciden. El conjunto discreto puede producir oscilaciones y no se ajusta un T2* exponencial.
2. **E02 · De la señal al espectro.** El ejemplo aprobado combina dos tonos complejos de −40 y +80 Hz con T2* de 80 ms. Se toman 512 muestras a 1024 Hz. La separación entre intervalos de la FFT es de 2 Hz. Se pueden aislar las componentes, comparar las cuadraturas, variar el ruido reproducible y explorar la interferencia y la fase del pico dominante.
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
