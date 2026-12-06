Evaluación experimental de cuatro arquitecturas de agentes de IA en el mantenimiento de seis proyectos REST de inventarios

[Autores: nombres y apellidos de los integrantes]

Facultad de Ingeniería de Sistemas e Informática, Universidad Nacional Mayor de San Marcos, Lima, Perú

[Correos institucionales de los autores]

**Resumen—Este artículo presenta una evaluación experimental de cuatro arquitecturas de agentes de inteligencia artificial (IA) en tareas de mantenimiento de software: agente único directo, agente único con autorrevisión, dos agentes con revisión cruzada y tres agentes con desarrollo, revisión y corrección. Las tres últimas reproducen, de forma automatizada, prácticas clásicas de revisión técnica: autorrevisión, revisión por pares e inspección con roles separados. El estudio se delimita a seis proyectos REST de gestión de inventarios desarrollados con Python y FastAPI, cada uno con una tarea de mantenimiento correctivo o perfectivo según ISO/IEC/IEEE 14764. Se ejecutaron 72 trayectorias (4 arquitecturas × 6 proyectos × 3 repeticiones) con un mismo modelo de lenguaje, temperatura cero y un presupuesto común de 30 llamadas. Con ISO/IEC 25010:2023 como referencia, se midió la calidad externa mediante el porcentaje de pruebas de aceptación ocultas aprobadas, diseñadas con particiones de equivalencia y valores límite y trazadas a cada criterio de aceptación. La calidad interna se midió con la complejidad ciclomática, la duplicación y la deuda técnica estimada por SonarQube; se registraron además tiempo y tokens. Las cuatro arquitecturas aprobaron el 100 % de las pruebas ocultas y no difirieron en complejidad, duplicación ni deuda técnica; todas eliminaron la duplicación intencional del proyecto de reposición. El costo, en cambio, difirió de forma marcada: la autorrevisión multiplicó por casi seis la mediana de tokens del agente único, mientras que la revisión cruzada tuvo un costo cercano al de este. Los revisores emitieron veredicto en la mitad de las trayectorias y sus 39 observaciones no señalaron ningún defecto funcional. El aporte es un protocolo reproducible, publicado con su código, y criterios para orientar pilotos de adopción en equipos empresariales.**

***Palabras clave—calidad de software; agentes de inteligencia artificial; sistemas multiagente; revisión técnica; mantenibilidad; ISO/IEC 25010; evaluación experimental.***

# I. INTRODUCCIÓN

Los agentes basados en modelos de lenguaje pueden navegar repositorios, editar archivos y ejecutar pruebas. SWE-bench [1] y SWE-agent [2] muestran que la evaluación debe acercarse a tareas de ingeniería de software y a entornos de ejecución, en lugar de limitarse a fragmentos aislados de código. En paralelo, propuestas de colaboración por roles, como MetaGPT [3] y ChatDev [4], han motivado el uso de flujos multiagente. Sin embargo, una mejor resolución de tareas no implica necesariamente una mejor mantenibilidad del producto, ni justifica por sí misma una mayor complejidad operativa.

El estudio se inscribe en la aplicación de la IA al mantenimiento y al aseguramiento de la calidad del software, una de las tendencias que están redefiniendo la disciplina. En empresas que mantienen servicios de inventarios, las modificaciones deben cumplir reglas de negocio, evitar regresiones y facilitar cambios posteriores. Este trabajo compara cuatro configuraciones de agentes sobre seis proyectos pequeños y controlados de API REST, con ISO/IEC 25010:2023 como referencia conceptual [5]. Las configuraciones con revisor se interpretan como automatizaciones de las revisiones técnicas tradicionales. El objetivo no es certificar conformidad ISO ni extrapolar automáticamente los resultados a grandes corporaciones.

# II. MARCO TEÓRICO Y ANTECEDENTES

## A. Calidad del producto: calidad interna y externa

Crosby definió la calidad como conformidad con los requisitos [19] y Juran como adecuación al uso [20]. ISO/IEC 25010:2023 operacionaliza ambas ideas en un modelo de calidad de producto con nueve características [5]. Se adopta la edición de 2023, vigente, en lugar de la de 2011 (ocho características), porque es la que hoy se referencia para especificar y evaluar productos. Conviene distinguir la **calidad externa**, observable al ejecutar el producto, de la **calidad interna**, inferida de propiedades estáticas del código; la calidad en uso queda fuera del alcance de este estudio. La Tabla I relaciona cada métrica con la característica y la subcaracterística correspondientes.

TABLA I. MAPEO DE LAS MÉTRICAS A ISO/IEC 25010:2023

| Métrica | Vista de calidad | Característica | Subcaracterística |
|---|---|---|---|
| M1 — % de pruebas ocultas aprobadas | Externa | Adecuación funcional | Corrección funcional |
| M2 — Complejidad ciclomática | Interna | Mantenibilidad | Analizabilidad, capacidad de ser probado |
| M3 — Duplicación de líneas | Interna | Mantenibilidad | Modularidad, reusabilidad |
| M4 — Deuda técnica estimada | Interna | Mantenibilidad | Modificabilidad |

La complejidad ciclomática de McCabe mide el número de caminos linealmente independientes de un grafo de flujo: V(G) = E − N + 2P [13]. La deuda técnica se estima con el método SQALE, que traduce las incidencias detectadas por reglas en minutos de remediación [14]. Ese valor refleja las incidencias reconocidas por las reglas de SonarQube y no el costo económico efectivo del mantenimiento [6], aunque se relaciona con el costo de la no-calidad: el retrabajo que el código introduce en cambios futuros [21]. Una revisión multivocal sobre deuda técnica en el desarrollo asistido por modelos de lenguaje señala riesgos en código, diseño y documentación, así como las limitaciones de las métricas disponibles [7]. Esto justifica estudiar en conjunto el cumplimiento funcional y las señales de mantenibilidad.

## B. Mantenimiento de software

ISO/IEC/IEEE 14764, derivada del proceso de mantenimiento de ISO/IEC/IEEE 12207, distingue, entre otros, el mantenimiento **correctivo** (corregir defectos descubiertos) y el **perfectivo** (mejorar o ampliar el producto) [15]. Las seis tareas del estudio se clasifican según esa norma (Tabla II).

## C. Revisiones técnicas y su automatización con agentes

Las revisiones técnicas son una práctica central del control de calidad. La inspección formal propuesta por Fagan organiza la revisión en roles separados (autor, revisor y moderador) y emplea listas de verificación [16]. Las arquitecturas evaluadas reproducen variantes de estas prácticas: A2 es una **autorrevisión** (*desk check*); A3, una **revisión por pares** autor–revisor; y A4, una **inspección con roles separados** (autor, revisor y corrector). El revisor de A3 y A4 recibe una lista de verificación explícita: criterios de aceptación, casos borde, códigos HTTP, validaciones, regresiones y duplicación. Desde la distinción entre aseguramiento (SQA) y control de calidad (QC) [21], el estudio es de **control de calidad del producto**, porque se evalúan los parches. Los agentes revisores, en cambio, ejercen una función de aseguramiento automatizado y temprano (*shift-left*) dentro del proceso.

## D. Arquitecturas de agentes para ingeniería de software

Un agente único ejecuta un ciclo de interpretación, edición y comprobación, mientras que los sistemas multiagente reparten las etapas entre roles especializados. He, Treude y Lo [8] sintetizan las aplicaciones y los desafíos de estos sistemas en ingeniería de software; MetaGPT [3] y ChatDev [4] describen diseños basados en la coordinación entre roles. La comparación propuesta busca aislar el efecto de la organización del trabajo, manteniendo constantes el modelo base, el repositorio, las herramientas y el presupuesto.

## E. Evidencia comparativa y salvedad bibliográfica

Yu et al. [9] describen una comparación controlada entre un agente y múltiples agentes sobre problemas de programación, atendiendo a la corrección, la complejidad y el tiempo. La fuente pública consultada lo identifica como un manuscrito enviado a una revista, sin confirmación de publicación revisada por pares. Además, sus tareas de estilo LeetCode difieren del mantenimiento de repositorios, por lo que se emplea como antecedente preliminar.

# III. PROBLEMA, OBJETIVOS E HIPÓTESIS

## A. Problema y pregunta de investigación

No está suficientemente delimitado si aumentar el número de agentes mejora la calidad del código modificado en tareas de mantenimiento de servicios REST, ni si esas mejoras, de existir, conllevan un mayor esfuerzo operativo. Pregunta: ¿cómo varían la corrección funcional, la complejidad ciclomática, la duplicación de código y la deuda técnica estimada entre cuatro arquitecturas de agentes de IA, aplicadas a seis proyectos de inventarios en condiciones controladas?

## B. Objetivo general y objetivos específicos

Objetivo general: comparar experimentalmente cuatro arquitecturas de agentes de IA en tareas de mantenimiento de seis proyectos REST en Python/FastAPI, mediante indicadores de adecuación funcional y mantenibilidad inspirados en ISO/IEC 25010:2023.

Objetivos específicos:
1. Construir proyectos y tareas reproducibles.
2. Fijar las cuatro condiciones, el modelo y los presupuestos.
3. Evaluar los parches con pruebas ocultas y análisis estático.
4. Contrastar los resultados por proyecto y documentar tiempos, tokens y limitaciones, para orientar pilotos empresariales.

## C. Hipótesis contrastables

- **H1 (funcional):** el porcentaje de pruebas independientes aprobadas difiere entre al menos dos de las cuatro arquitecturas.
- **H2 (mantenibilidad):** al menos una de las métricas predefinidas (complejidad, duplicación o esfuerzo de remediación) difiere entre arquitecturas.
- **H3 (eficiencia):** el tiempo total de ejecución o los tokens consumidos difieren entre las cuatro arquitecturas.

Las hipótesis no presuponen la superioridad de los sistemas multiagente: se contrastan de forma exploratoria y se reportan también los resultados nulos.

# IV. METODOLOGÍA

## A. Diseño, escenario y unidad de análisis

Se trata de un experimento cuantitativo de medidas repetidas por proyecto, con cuatro condiciones (las arquitecturas) y seis bloques (los proyectos). Cada bloque es un repositorio independiente de Python/FastAPI con almacenamiento en memoria. Cada repositorio tiene:
- una versión base congelada, de 137 a 187 líneas en el módulo principal;
- una tarea de mantenimiento redactada como historia de usuario, con 5 o 6 criterios de aceptación verificables;
- 4 o 5 pruebas visibles de regresión;
- 12 pruebas de aceptación ocultas.

La Tabla II resume los proyectos.

TABLA II. PROYECTOS, TAREAS Y PRUEBAS

| Proyecto | Tarea de mantenimiento | Tipo (ISO/IEC/IEEE 14764) | Criterios | Pruebas ocultas | Cobertura de las ocultas* |
|---|---|---|---|---|---|
| P1 catálogo | SKU normalizado y único en alta, edición y carga masiva atómica | Correctivo | 6 | 12 | 94 % |
| P2 existencias | Reporte de stock bajo por almacén activo | Perfectivo | 5 | 12 | 90 % |
| P3 movimientos | Impedir saldo negativo; reversiones únicas | Correctivo | 6 | 12 | 98 % |
| P4 reservas | Cancelación total y parcial; filtro por estado | Perfectivo | 6 | 12 | 97 % |
| P5 auditoría | Validaciones, sin autoaprobación, filtros y paginación | Correctivo + perfectivo | 5 | 12 | 98 % |
| P6 reposición | Unificar cálculo duplicado; cantidad a pedir | Perfectivo (refactorización) | 5 | 12 | 97 % |

\*Cobertura de sentencias y ramas de las pruebas ocultas sobre la solución de referencia (pytest-cov).

*Calibración mediante piloto.* Tal como preveía el diseño, la dificultad de los proyectos se validó en un piloto. Una primera versión (64–86 líneas y 7–8 pruebas ocultas) se ejecutó con las cuatro arquitecturas y una repetición (24 trayectorias). Todas las trayectorias aprobaron el 100 % de las pruebas ocultas y SonarQube no detectó duplicación ni deuda en ningún caso: un efecto techo que impedía discriminar entre condiciones. En consecuencia, se ampliaron los proyectos y sus tareas:
- cada tarea afecta ahora a varios endpoints;
- se incluyen casos borde explícitos (atomicidad, desempates, rangos inclusivos y distinción entre las respuestas 404, 409 y 422);
- P6 incorpora una duplicación real detectable por SonarQube (29,1 % de líneas duplicadas en la base).

Los datos del piloto no se incluyen en el análisis principal.

*Calibración del modelo.* Con los proyectos ampliados se ejecutó el agente A1 con cinco modelos de distinto tamaño. Los tres modelos que operaron bien las herramientas aprobaron el 100 % de las pruebas ocultas en los seis proyectos. Los dos más pequeños dejaron de invocar herramientas a los pocos turnos y no produjeron cambios, con el mismo resultado en A1, A3 y A4. Un modelo así mide su incapacidad de operar herramientas y no el efecto de la arquitectura, por lo que se mantuvo el modelo fijado inicialmente.

## B. Arquitecturas y trayectorias

La Fig. 1 resume las cuatro condiciones:
- **A1:** agente único que implementa y entrega el cambio.
- **A2:** agente único con una etapa explícita de autorrevisión en la misma conversación.
- **A3:** dos agentes, implementador y revisor. El revisor trabaja con un contexto nuevo (la tarea y el diff), no puede editar archivos y emite un veredicto estructurado; si rechaza, el implementador corrige con sus observaciones.
- **A4:** tres agentes, implementador, revisor y corrector. El corrector recibe, con un contexto nuevo, la tarea, el diff y las observaciones.

Cada condición se repitió tres veces sobre cada proyecto desde el mismo commit inicial: 4 × 6 × 3 = 72 trayectorias. Una trayectoria es una ejecución completa que produce un parche o un fallo documentado.

[FIGURA: results/figures/fig_arquitecturas.png]

Fig. 1. Arquitecturas evaluadas. Los colores distinguen los roles de implementación, revisión y corrección.

## C. Configuración experimental

TABLA III. CONFIGURACIÓN EXPERIMENTAL

| Parámetro | Valor |
|---|---|
| Modelo de lenguaje | DeepSeek V4.1 Flash (`deepseek/deepseek-v4.1-flash-1017`) vía OpenRouter, API compatible con OpenAI |
| Temperatura | 0 (semilla del proveedor: 2026) |
| Presupuesto máximo por trayectoria | 30 llamadas al modelo, compartido entre roles |
| Reparto del presupuesto | A1: 30 · A2: 20 + resto · A3: 18 / 5 / resto · A4: 15 / 5 / resto (implementador / revisor / corrección) |
| Máx. tokens de salida por llamada | 4096 |
| Tiempo máximo por trayectoria | 900 s |
| Herramientas | listar, leer y escribir archivos; ejecutar pruebas visibles; finalizar (el revisor no puede escribir) |
| Orquestador | implementación propia en Python (bucle con llamadas a herramientas, sin frameworks de agentes) |
| Entorno | Python 3.10.20, FastAPI 0.162.5, Pydantic 2.14.4, pytest 9.2.0, Radon 6.0.1, SonarQube Community 26.12, SciPy 1.15.3 |
| Repeticiones | 3 |
| Orden de ejecución | aleatorizado globalmente con semilla fija (2026) |

*Gestión de la configuración para la reproducibilidad.* Cada trayectoria trabaja en una copia limpia del proyecto con su propio repositorio git, y el commit base se etiqueta. Al terminar se guardan:
- el `patch.diff` contra esa base;
- el registro de cada llamada al modelo (tokens, herramientas invocadas y motivo de término);
- una copia del código final.

Por cada trayectoria quedan registrados además las versiones de las herramientas, el modelo, la semilla y un hash de los prompts. El código del experimento está disponible en el repositorio del equipo.

## D. Instrumentos y métricas operacionales

La Fig. 2 muestra el flujo de evaluación, idéntico para todas las trayectorias.

[FIGURA: results/figures/fig_pipeline.png]

Fig. 2. Flujo de ejecución y evaluación de una trayectoria.

**M1 — Corrección funcional (%):** 100 × pruebas ocultas aprobadas / pruebas ocultas. Se mide con pytest y el TestClient de FastAPI [10], [11]. Los parches que impiden recolectar las pruebas cuentan como 0 %.

*Diseño de las pruebas ocultas.* Son pruebas de aceptación de caja negra a nivel de API (sistema), diseñadas con particiones de equivalencia y análisis de valores límite [17]. Por ejemplo, un precio igual a cero o negativo, una existencia igual al punto de reorden, o una cancelación parcial por la cantidad exacta y por una unidad más. También incluyen pruebas de regresión de los endpoints existentes. Una matriz de trazabilidad asocia cada criterio de aceptación con al menos una prueba oculta (material complementario), y la cobertura sobre la solución de referencia oscila entre 90 % y 98 % (Tabla II). Las pruebas visibles solo cubren comportamiento existente y le sirven al agente como oráculo de retroalimentación. Las ocultas nunca se exponen, porque las herramientas del agente rechazan esas rutas, lo que reduce el riesgo de sobreajuste.

**M2 — Complejidad ciclomática:** complejidad media de las funciones añadidas o modificadas, obtenida con Radon [12]. Se registran también la variación de la complejidad total de los archivos modificados respecto de la base y, como variable de contexto, el tamaño del parche en líneas añadidas y eliminadas.

**M3 — Duplicación (%) y M4 — Deuda técnica estimada (min):** medidas de SonarQube [6] sobre el código final y sobre la base congelada de cada proyecto. Se reporta la **variación respecto de la base** (final − base) y el valor absoluto final. Se optó por el delta en lugar del periodo de "código nuevo" de SonarQube porque cada trayectoria es un análisis aislado; el delta aproxima la duplicación y la deuda introducidas por el parche.

*Quality gate del experimento.* El flujo de la Fig. 2 funciona como un quality gate automático. Un parche lo supera si cumple tres condiciones: M1 = 100 %, M3 Δ ≤ 0 (no introduce duplicación) y M4 Δ ≤ 0 (no introduce deuda).

**Variables complementarias:** duración total (s), tokens de entrada y salida, y número de llamadas al modelo, para H3.

## E. Procedimiento de recolección

El procedimiento constó de cinco fases:
1. **Construcción.** Se crearon los repositorios, las historias de usuario y las pruebas visibles y ocultas, y se validaron automáticamente: la base pasa las pruebas visibles y falla al menos una oculta, y la referencia pasa todas.
2. **Piloto y calibración** (Sección IV-A).
3. **Ejecución** de las 72 trayectorias en orden aleatorizado y en entornos aislados.
4. **Evaluación.** Se ejecutaron las pruebas ocultas y el análisis estático de todos los parches, con las mismas versiones y reglas de Radon y SonarQube.
5. **Revisión** de las trayectorias con término anómalo (tope de llamadas alcanzado o abandono del uso de herramientas) y del comportamiento de los revisores, incluida la clasificación de sus observaciones.

## F. Plan de análisis y validez

La comparación principal toma el proyecto como bloque (n = 6). Para evitar la pseudorreplicación, primero se resume cada combinación de arquitectura y proyecto con la mediana de sus tres repeticiones, y luego se contrastan las condiciones. Se informan medianas y rangos, junto con la prueba de Friedman y el coeficiente W de Kendall como tamaño de efecto. Dada la baja potencia, estos contrastes son solo exploratorios. H2 se interpreta por indicador, con advertencia sobre las comparaciones múltiples. Las trayectorias truncadas o fallidas se mantienen en el análisis.

Amenazas a la validez:
- seis proyectos pequeños del mismo dominio limitan la generalización;
- se usa un solo modelo de lenguaje;
- el revisor y el implementador comparten modelo, lo que puede sesgar la revisión;
- la variabilidad del modelo y las reglas del análisis estático afectan las medidas;
- un M1 de 100 % no demuestra la ausencia de defectos, porque las pruebas solo pueden mostrar su presencia [18]: indica que el parche supera los casos diseñados;
- no se miden atributos de mantenibilidad como el acoplamiento y la cohesión.

# V. RESULTADOS

Se ejecutaron las 72 trayectorias planificadas sin fallos de orquestación, en 56 min con tres trayectorias en paralelo; el costo total del modelo fue inferior a US$ 1. De ellas, 51 terminaron con la finalización explícita del agente o la aprobación del revisor, y 21 alcanzaron el tope de llamadas de su fase o de la trayectoria. Ninguna trayectoria abandonó el uso de herramientas. Las tablas resumen, por arquitectura, la mediana y el rango sobre los seis proyectos; cada proyecto aporta la mediana de sus tres repeticiones.

TABLA IV. MÉTRICAS DE PRODUCTO POR ARQUITECTURA — MEDIANA [MÍN–MÁX] SOBRE 6 PROYECTOS

| Arquitectura | M1 (% pruebas ocultas) | M2 (CC media) | M2 Δ (CC total vs. base) | M3 Δ (% duplicación) | M4 Δ (deuda, min) |
|---|---|---|---|---|---|
| A1 | 100 [100–100] | 3,62 [1,88–9,00] | 9,5 [0–21] | 0,0 [−29,1–0,0] | 0 [0–0] |
| A2 | 100 [100–100] | 3,33 [2,00–6,00] | 10,0 [1–21] | 0,0 [−29,1–0,0] | 0 [0–0] |
| A3 | 100 [100–100] | 3,97 [1,88–10,00] | 10,0 [0–21] | 0,0 [−29,1–0,0] | 0 [0–0] |
| A4 | 100 [100–100] | 3,92 [2,00–9,00] | 10,0 [0–25] | 0,0 [−29,1–0,0] | 0 [0–0] |

- **Corrección funcional (M1).** Las 72 trayectorias aprobaron las 12 pruebas ocultas de su proyecto (Fig. 3).
- **Complejidad (M2).** La complejidad media de las funciones añadidas o modificadas osciló entre 1,88 y 10,00, con medianas de 3,33 a 3,97 por arquitectura. El aumento de la complejidad total de los archivos modificados tuvo una mediana de 9,5 a 10 (Fig. 4).
- **Duplicación (M3).** En P1–P5 no hubo variación respecto de la base. En P6, las cuatro arquitecturas redujeron la duplicación de 29,1 % a 0 % en todas las repeticiones.
- **Deuda técnica (M4).** SonarQube no registró incidencias de mantenibilidad ni en las bases ni en ningún código final.
- **Quality gate.** En consecuencia, los 72 parches (18 por arquitectura) superaron el quality gate del experimento.

TABLA V. EFICIENCIA POR ARQUITECTURA — MEDIANA [MÍN–MÁX] SOBRE 6 PROYECTOS

| Arquitectura | Tiempo (s) | Tokens de entrada | Tokens de salida | Llamadas al modelo | Líneas añadidas |
|---|---|---|---|---|---|
| A1 | 26 [17–97] | 46 579 [16 002–210 010] | 4 844 [2 388–19 472] | 10 [5–23] | 53 |
| A2 | 131 [71–178] | 271 938 [212 343–405 911] | 23 928 [13 951–39 408] | 28 [22–30] | 110 |
| A3 | 57 [39–146] | 43 873 [38 554–209 197] | 11 744 [8 001–26 173] | 12 [10–23] | 39 |
| A4 | 75 [36–141] | 71 466 [34 341–131 011] | 13 924 [7 373–18 689] | 15 [10–20] | 49 |

La mediana de tokens totales fue de 51 363 (A1), 301 413 (A2), 53 751 (A3) y 85 280 (A4) (Fig. 5); la Fig. 6 muestra la duración. A2 agotó el presupuesto de 30 llamadas en 10 de sus 18 trayectorias, frente a 2 (A1), 4 (A3) y 5 (A4).

TABLA VI. PRUEBA DE FRIEDMAN (BLOQUES = PROYECTOS, n = 6, k = 4)

| Métrica | χ² | p | W de Kendall |
|---|---|---|---|
| M1 | — | — | sin variación |
| M2 (CC media) | 2,03 | 0,566 | 0,11 |
| M2 Δ (CC total) | 0,78 | 0,855 | 0,04 |
| M3 Δ | — | — | sin variación entre arquitecturas |
| M4 Δ | — | — | sin variación |
| Tokens totales | 12,60 | 0,006 | 0,70 |
| Tiempo | 14,60 | 0,002 | 0,81 |

*Análisis exploratorio de baja potencia.*

[FIGURA: results/figures/fig_m1_boxplot.png]

Fig. 3. M1 por arquitectura (cada punto es un proyecto).

[FIGURA: results/figures/fig_m2_boxplot.png]

Fig. 4. M2 (complejidad ciclomática media) por arquitectura.

[FIGURA: results/figures/fig_tokens_bar.png]

Fig. 5. Tokens totales medianos por arquitectura.

[FIGURA: results/figures/fig_tiempo_bar.png]

Fig. 6. Duración mediana por arquitectura.

*Revisiones.* En A3 y A4 el revisor emitió su veredicto en 18 de 36 trayectorias. En las restantes agotó su tope de cinco llamadas leyendo archivos y ejecutando pruebas, sin llegar a llamar a la herramienta de veredicto (Tabla VII). De los 18 veredictos, 17 fueron aprobaciones y solo uno activó la etapa de corrección de A4.

TABLA VII. REVISIONES Y MOTIVO DE TÉRMINO (18 TRAYECTORIAS POR ARQUITECTURA)

| Arquitectura | Revisor emitió veredicto | Aprobadas | Rechazadas → corrección | Terminó con finalización o aprobación | Alcanzó el tope de llamadas |
|---|---|---|---|---|---|
| A1 | — | — | — | 16 | 2 |
| A2 | — | — | — | 8 | 10 |
| A3 | 9 | 9 | 0 | 14 | 4 |
| A4 | 9 | 8 | 1 | 13 | 5 |

Siguiendo la práctica de registrar los defectos hallados en una inspección [16], las 39 observaciones de los revisores se clasificaron por tipo (Tabla VIII). Ninguna correspondió a un incumplimiento de los criterios de aceptación, lo que es coherente con M1 = 100 %. El único rechazo se debió a archivos temporales que el implementador dejó en el parche (higiene del cambio), no a un defecto funcional.

TABLA VIII. OBSERVACIONES DE LOS REVISORES POR TIPO (A3 Y A4, 18 VEREDICTOS)

| Tipo de observación | n | Ejemplo |
|---|---|---|
| Precedencia o formato de códigos HTTP | 15 | 422 antes que 404 cuando el parámetro y el recurso son inválidos |
| Duplicación o diseño | 8 | extraer una función auxiliar para un bucle repetido |
| Robustez y casos borde no especificados | 8 | redondeo en coma flotante antes de `ceil`; zonas horarias |
| Artefactos en el parche | 3 | archivos de prueba temporales vacíos |
| Pruebas visibles faltantes | 3 | no se añadieron pruebas para el comportamiento nuevo |
| Estilo o interpretación | 2 | orden de argumentos de `Field` |
| **Total** | **39** | ninguna afecta a los criterios de aceptación |

# VI. DISCUSIÓN

**H1 (corrección funcional).** No se observaron diferencias: las cuatro arquitecturas resolvieron todas las tareas, por lo que H1 no se sostiene en este escenario. El resultado debe leerse junto con la calibración. El efecto techo persistió tras ampliar los proyectos y con los tres modelos competentes probados; los modelos que no lo alcanzaron fallaron por no operar las herramientas, también con revisor y corrector. Para tareas de mantenimiento acotadas y bien especificadas, un agente único con un modelo actual ya alcanza el máximo medible, y añadir roles no aporta corrección adicional. Esto no contradice que la colaboración por roles ayude en tareas más largas o ambiguas, como sugieren los trabajos multiagente [3], [4], [8]: delimita en qué condiciones esa ventaja deja de observarse.

**H2 (mantenibilidad).** Tampoco hubo diferencias en complejidad (p = 0,57 y p = 0,86) ni en duplicación o deuda técnica.
- *P6.* Todas las arquitecturas, incluido el agente único, eliminaron la duplicación intencional al centralizar el cálculo del punto de reorden, porque el propio criterio de aceptación ("un único cálculo") lo inducía. Un requisito verificable y explícito resultó más eficaz para mejorar la calidad interna que añadir un revisor.
- *Deuda técnica.* SonarQube no registró deuda en ningún parche. Con módulos de 80 a 135 líneas efectivas y parches de 40 a 110 líneas, las reglas del analizador apenas encuentran incidencias, lo que limita la sensibilidad de M4 en proyectos de este tamaño.
- *Complejidad.* La complejidad añadida (mediana de 9,5 a 10 puntos) responde sobre todo a la lógica de negocio que exige cada tarea, no a la arquitectura.

**H3 (eficiencia).** Es la única hipótesis con evidencia clara (tokens: W = 0,70; tiempo: W = 0,81). Contra la intuición de que más agentes implican más costo, la arquitectura más cara fue la autorrevisión (A2):
- al continuar en la misma conversación, cada llamada adicional reenvía todo el historial;
- la instrucción de revisar y volver a finalizar llevó al agente a iterar hasta agotar el presupuesto en 10 de 18 trayectorias;
- produjo parches más largos (mediana de 110 líneas) sin mejorar ninguna métrica.

La revisión cruzada (A3) costó casi lo mismo que el agente único, porque el revisor trabaja con un contexto nuevo y breve (la tarea y el diff); A4 fue algo más cara. En términos de costo-beneficio, ninguna arquitectura multiagente compensó su costo adicional en estas tareas, y la autorrevisión en la misma conversación fue la opción menos eficiente.

**Las revisiones automatizadas como práctica de calidad.** Vistas como revisiones técnicas [16], las revisiones automatizadas fueron un filtro poco efectivo en este escenario:
- la mitad de los revisores no llegó a emitir veredicto dentro de su presupuesto;
- cuando lo hicieron, aprobaron 17 de 18 parches;
- sus observaciones se concentraron en precedencias de códigos HTTP, oportunidades de refactorización y robustez fuera de la especificación (Tabla VIII), es decir, en mejoras y no en defectos.

Con un implementador que ya resuelve la tarea, un revisor del mismo modelo encuentra pocos defectos, lo que es coherente con el sesgo de usar el mismo modelo para producir y revisar. A diferencia de una inspección de Fagan, aquí no existe un moderador que garantice que la revisión concluya. El tope de cinco llamadas del revisor (15 % del presupuesto) resultó insuficiente para explorar y dictaminar, un parámetro de diseño que conviene ajustar en futuros pilotos. Aun así, las observaciones sobre precedencia de códigos HTTP y casos borde no especificados señalan ambigüedades reales de los requisitos, un aporte propio de la revisión temprana (*shift-left*) que las pruebas de aceptación no capturan.

**Comparación con la literatura.** Yu et al. [9] reportan ventajas acotadas de los sistemas multiagente en problemas de programación. Aquí, en el mantenimiento de repositorios pequeños y con un modelo más reciente, no se observaron ventajas de calidad, pero sí diferencias de costo. Dado el estado de publicación de [9] y las diferencias de tarea, el contraste se plantea con cautela.

**Amenazas observadas.**
1. Efecto techo en M1 y baja sensibilidad de M4, por el tamaño de los proyectos.
2. Un solo modelo en la corrida principal; la calibración con cinco modelos solo mitiga parcialmente esta amenaza.
3. Algunos agentes crearon o modificaron archivos de prueba propios pese a la instrucción en contra. No afecta a M1, porque las pruebas ocultas están separadas, pero sí al tamaño del parche.
4. Las 24 trayectorias de la primera repetición reutilizaron claves de proyecto de SonarQube del piloto, lo que invalida el quality gate predeterminado de SonarQube basado en código nuevo. Por eso se definió el quality gate propio sobre los deltas, que no se ve afectado.
5. La temperatura cero no elimina por completo la variabilidad del proveedor.

# VII. CONCLUSIONES

Se evaluaron cuatro arquitecturas de agentes de IA (agente único, autorrevisión, revisión cruzada y desarrollo-revisión-corrección) en 72 trayectorias de mantenimiento sobre seis proyectos REST de inventarios, con un mismo modelo y un presupuesto común. Las cuatro alcanzaron el máximo de corrección funcional y no difirieron en complejidad, duplicación ni deuda técnica estimada. Las diferencias aparecieron solo en el costo operativo: la autorrevisión en la misma conversación fue la más costosa y la revisión cruzada tuvo un costo similar al del agente único. Interpretadas como revisiones técnicas, las revisiones automatizadas aportaron observaciones de mejora, pero no detectaron defectos ni cambiaron el resultado funcional.

Para pilotos empresariales con tareas de mantenimiento acotadas y bien especificadas, los resultados sugieren:
- comenzar con un agente único, requisitos verificables y pruebas de aceptación sólidas y trazables;
- reservar las arquitecturas con revisores para tareas en las que el agente único falle de forma medible;
- si se usa revisión, darle al revisor un contexto independiente y un presupuesto suficiente para emitir su dictamen;
- evitar los bucles de autorrevisión en la misma conversación.

Las principales limitaciones son el tamaño y la homogeneidad de los proyectos, que producen un efecto techo en la corrección funcional y baja sensibilidad de la deuda técnica, y el uso de un único modelo en la corrida principal. Como trabajo futuro se propone:
- repetir el protocolo con repositorios reales y tareas de mayor alcance;
- incluir varios modelos como factor experimental;
- probar revisores con más presupuesto o de un modelo distinto al del implementador;
- añadir métricas de mantenibilidad como el acoplamiento y la cohesión.

# APÉNDICE. EVIDENCIAS DE EJECUCIÓN

Las siguientes figuras reproducen la salida real de las herramientas del experimento.

[FIGURA: docs/capturas/cap2_check_projects.png]

Fig. 7. Validación automática de los seis proyectos: la base pasa las pruebas visibles y falla al menos una oculta, y la referencia pasa todas.

[FIGURA: docs/capturas/cap3_trayectoria.png]

Fig. 8. Registro de una trayectoria de A4 (P2): el revisor rechaza el parche y el corrector lo modifica.

[FIGURA: docs/capturas/cap4_patch.png]

Fig. 9. Fragmento del `patch.diff` generado en esa trayectoria.

[FIGURA: docs/capturas/cap5_pruebas_ocultas.png]

Fig. 10. Ejecución de las 12 pruebas ocultas sobre el código final de esa trayectoria.

[FIGURA: docs/capturas/cap6_radon.png]

Fig. 11. Complejidad ciclomática por función calculada con Radon.

[FIGURA: docs/capturas/cap8_analyze.png]

Fig. 12. Resumen del análisis de las 72 trayectorias.

# REFERENCIAS

[1] C. E. Jimenez, J. Yang, A. Wettig, S. Yao, K. Pei, O. Press y K. Narasimhan, "SWE-bench: Can language models resolve real-world GitHub issues?," en Proc. ICLR, 2024. Disponible: https://openreview.net/forum?id=VTF8yNQM66

[2] J. Yang, C. E. Jimenez, A. Wettig, K. Lieret, S. Yao, K. Narasimhan y O. Press, "SWE-agent: Agent-computer interfaces enable automated software engineering," en Advances in Neural Information Processing Systems, vol. 37, 2024.

[3] S. Hong et al., "MetaGPT: Meta programming for a multi-agent collaborative framework," en Proc. ICLR, 2024. Disponible: https://proceedings.iclr.cc/

[4] C. Qian et al., "ChatDev: Communicative agents for software development," en Proc. 62nd Annual Meeting of the ACL, 2024, pp. 15174–15186, doi: 10.18653/v1/2024.acl-long.810.

[5] ISO/IEC, ISO/IEC 25010:2023, Systems and software engineering — SQuaRE — Product quality model, 2.ª ed., nov. 2023. Disponible: https://www.iso.org/standard/78176.html

[6] SonarSource, "Understanding measures and metrics," SonarQube Server Documentation, 2026. Disponible: https://docs.sonarsource.com/sonarqube-server/user-guide/code-metrics/metrics-definition

[7] R. Ehsani, S. Rawal, Y. Cai y P. Chatterjee, "Faster code, deeper debt? A multivocal literature review on technical debt and its early signs in LLM-assisted software development," ACM Transactions on Software Engineering and Methodology, 2026, doi: 10.1145/3820165.

[8] J. He, C. Treude y D. Lo, "LLM-based multi-agent systems for software engineering: Literature review, vision, and the road ahead," ACM Transactions on Software Engineering and Methodology, vol. 34, núm. 5, art. 124, 2025, doi: 10.1145/3712003.

[9] L. Yu, E. Alégroth, P. Chatzipetrou y T. Gorschek, "Single-agent versus multi-agent LLM systems for automated programming: A controlled experiment in software engineering," manuscrito enviado a ACM TOSEM, 2025; estado de publicación revisada por pares no confirmado. Disponible: https://liang-y-yu.github.io/publication/2025-10-01-paper-title-number-10

[10] FastAPI, "Testing," documentación oficial. Disponible: https://fastapi.tiangolo.com/tutorial/testing/

[11] pytest Development Team, "Get started," pytest Documentation. Disponible: https://docs.pytest.org/en/stable/getting-started.html

[12] Radon Contributors, "Using radon programmatically — Cyclomatic complexity," Radon Documentation, v. 6.0.1. Disponible: https://radon.readthedocs.io/en/stable/api.html

[13] T. J. McCabe, "A complexity measure," IEEE Transactions on Software Engineering, vol. SE-2, núm. 4, pp. 308–320, 1976, doi: 10.1109/TSE.1976.233837.

[14] J.-L. Letouzey, "The SQALE method for evaluating technical debt," en Proc. 3rd International Workshop on Managing Technical Debt (MTD), IEEE, 2012, pp. 31–36, doi: 10.1109/MTD.2012.6225997.

[15] ISO/IEC/IEEE, ISO/IEC/IEEE 14764:2022, Software engineering — Software life cycle processes — Maintenance, 2022.

[16] M. E. Fagan, "Design and code inspections to reduce errors in program development," IBM Systems Journal, vol. 15, núm. 3, pp. 182–211, 1976, doi: 10.1147/sj.153.0182.

[17] G. J. Myers, C. Sandler y T. Badgett, The Art of Software Testing, 3.ª ed. Hoboken, NJ, EE. UU.: Wiley, 2011.

[18] E. W. Dijkstra, "Notes on structured programming," en O.-J. Dahl, E. W. Dijkstra y C. A. R. Hoare, Structured Programming. Londres, Reino Unido: Academic Press, 1972, pp. 1–82.

[19] P. B. Crosby, Quality Is Free: The Art of Making Quality Certain. Nueva York, NY, EE. UU.: McGraw-Hill, 1979.

[20] J. M. Juran y A. B. Godfrey, Juran's Quality Handbook, 5.ª ed. Nueva York, NY, EE. UU.: McGraw-Hill, 1999.

[21] R. S. Pressman y B. R. Maxim, Software Engineering: A Practitioner's Approach, 9.ª ed. Nueva York, NY, EE. UU.: McGraw-Hill, 2020.
