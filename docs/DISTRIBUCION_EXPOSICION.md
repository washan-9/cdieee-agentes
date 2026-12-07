# Distribución del equipo: video-presentación del paper

**Paper:** *Evaluación experimental de cuatro arquitecturas de agentes de IA en el mantenimiento de seis proyectos REST de inventarios*
**Equipo:** Santiago · Piero · Angelo · Jeremy · Diego
**Fuente del paper:** `docs/paper/Paper_IEEE_final.pdf` (todas las rutas de este documento son del repositorio)

**Formato del entregable:** un solo video de **10 minutos** en el que los 5 presentan el paper, **2 minutos cada uno**. La base es la PPT del paper (unos 9 de los 10 min). En cuatro momentos se intercala un **clip corto del proyecto corriendo en la terminal** (10–20 s cada uno, alrededor de 1 min en total), que se inserta dentro de la diapositiva correspondiente y se narra encima. Diego graba todos los clips (sección 6).

---

## 1. El proyecto en una página (todos deben poder explicarlo)

**Qué hicimos.** Pusimos a agentes de IA (un modelo de lenguaje que lee archivos, escribe código y corre pruebas por sí solo) a hacer tareas de mantenimiento en 6 mini APIs de inventarios hechas en FastAPI. Comparamos 4 formas de organizarlos:

| Arquitectura | Cómo trabaja | Práctica de calidad que imita |
|---|---|---|
| **A1** | Un agente implementa y entrega | Ninguna (línea base) |
| **A2** | El mismo agente se autorrevisa en la misma conversación | Autorrevisión (*desk check*) |
| **A3** | Implementador + revisor independiente (solo lectura) | Revisión por pares |
| **A4** | Implementador + revisor + corrector | Inspección de Fagan (roles separados) |

Fueron **72 ejecuciones** (4 arquitecturas × 6 proyectos × 3 repeticiones), todas con el mismo modelo (DeepSeek V4.1 Flash), temperatura 0 y el mismo límite de 30 llamadas.

**Cómo medimos (ISO/IEC 25010):**
- **M1, calidad externa.** Porcentaje de **pruebas ocultas** aprobadas. Son 12 por proyecto y el agente nunca las ve.
- **M2–M4, calidad interna.** Complejidad ciclomática (Radon), duplicación y deuda técnica (SonarQube).
- **Costo.** Tiempo y tokens.

**Los 3 hallazgos:**
1. **Todas sacaron 100 % en las pruebas ocultas y la misma mantenibilidad.** Más agentes no dieron más calidad.
2. **El costo sí cambió mucho.** La **autorrevisión (A2) fue la más cara**: unos 301 mil tokens, casi **6 veces** lo que gastó un solo agente (51 mil). La revisión cruzada (A3) costó casi lo mismo que un solo agente.
3. **Los revisores casi no sirvieron como filtro.** La mitad no llegó a dar veredicto, aprobaron 17 de 18 parches y de sus 39 observaciones **ninguna era un defecto real**.

**Mensaje final.** Para tareas acotadas y bien especificadas, conviene **un solo agente con buenas pruebas de aceptación**. Los revisores se reservan para tareas donde un solo agente falle. Todo el experimento costó alrededor de **US$ 1**.

---

## 2. Reparto general

| Integrante | Bloque del paper que expone | Slides | Clip de terminal en su parte |
|---|---|---|---|
| **Santiago** | Introducción, problema, pregunta, objetivos e hipótesis | 1–3 | — |
| **Piero** | Marco teórico y sílabo: ISO 25010, McCabe, SQALE, Fagan, 14764 | 4–5 | — |
| **Angelo** | Metodología: proyectos, arquitecturas, pruebas ocultas, métricas y flujo | 6–9 | **Clip 1** (slide 7): validación de los 6 proyectos |
| **Jeremy** | Resultados: tablas, gráficos, Friedman y revisiones | 10–12 | **Clip 2** (slide 10): 12 pruebas ocultas pasando · **Clip 3** (slide 11): análisis estadístico |
| **Diego** | Discusión, conclusiones y demo | 13–16 | **Clip 4** (slide 14): un agente A4 trabajando |

> **Duración:** 10 min en total, **2 min por persona**, en el orden de la tabla. Cada clip se narra encima (voz en off), así que su tiempo está **dentro** de los 2 min de quien expone.

---

## 3. Qué expone cada uno

### 3.1 Santiago: Introducción y problema (slides 1–3)

**Debe dominar:**
- Qué es un agente de IA en programación: un modelo que usa herramientas (leer, escribir, correr pruebas) en un bucle.
- Por qué importa: herramientas como SWE-agent, MetaGPT y ChatDev ya existen y las empresas quieren adoptarlas.
- El problema: **nadie sabe bien si poner más agentes mejora la calidad del código o solo cuesta más**.

**Idea central (guion completo en la sección 4):**
> "Hoy los agentes de IA ya modifican código solos. La tendencia es ponerlos en equipo: uno programa, otro revisa, otro corrige. Pero ¿eso mejora la calidad del software o solo gasta más? Nuestra pregunta fue: ¿cómo varían la corrección funcional, la complejidad, la duplicación y la deuda técnica entre cuatro arquitecturas de agentes?"

**Hipótesis:** H1 la corrección cambia entre arquitecturas, H2 la mantenibilidad cambia y H3 el costo cambia. Hay que aclarar que **no asumimos que más agentes sea mejor**.

**Preguntas probables:**
- *¿Por qué inventarios?* Es un dominio con reglas de negocio claras (stock, reservas, auditoría), típico de empresa y fácil de verificar con pruebas.
- *¿Por qué no un proyecto real?* Para controlar variables: la misma dificultad, pruebas propias y repetibilidad. Los repositorios reales quedan como trabajo futuro.

### 3.2 Piero: Marco teórico y sílabo (slides 4–5)

**Debe dominar:**
- **Calidad interna frente a externa.** La externa se ve al ejecutar el programa (M1, las pruebas). La interna se ve en el código (M2–M4). La calidad en uso queda fuera de alcance.
- **ISO/IEC 25010:2023.** M1 corresponde a corrección funcional; M2 a analizabilidad y capacidad de prueba; M3 a modularidad y reusabilidad; M4 a modificabilidad. Se usa la versión 2023 (9 características) y no la de 2011 (8) porque es la vigente.
- **McCabe:** V(G) = E − N + 2P, el número de caminos independientes.
- **SQALE:** el método con el que SonarQube convierte las incidencias en minutos de deuda.
- **ISO/IEC/IEEE 14764:** mantenimiento correctivo (arreglar) y perfectivo (mejorar o ampliar).
- **Fagan (1976):** la inspección con roles. Este es el punto clave porque **cada arquitectura imita una práctica de revisión** (ver la tabla de la sección 1).
- **SQA frente a QC:** el estudio es control de calidad del producto (se evalúan los parches) y los revisores hacen un aseguramiento automatizado temprano (*shift-left*).

**Preguntas probables:**
- *¿Qué es la deuda técnica?* El costo futuro de arreglar código mal hecho. SonarQube la estima en minutos.
- *¿Cuál es la diferencia entre la autorrevisión y la revisión por pares?* En la autorrevisión el mismo autor revisa con todo su contexto. En la revisión por pares otro revisa sin saber cómo se hizo, solo con la tarea y el diff.

### 3.3 Angelo: Metodología (slides 6–9)

**Debe dominar:**
- **Los 6 proyectos.** P1 catálogo, P2 existencias, P3 movimientos, P4 reservas, P5 auditoría y P6 reposición. Cada uno tiene de 137 a 187 líneas, una tarea redactada como historia de usuario con 5–6 criterios, 4–5 pruebas visibles y 12 ocultas.
- **Pruebas ocultas.** Son de caja negra y se diseñaron con **particiones de equivalencia y valores límite**: por ejemplo, precio = 0 y precio negativo, o stock igual al punto de reorden. Cubren entre 90 % y 98 % de la solución de referencia y hay una **matriz de trazabilidad** de criterio a prueba. El agente nunca las ve, porque sus herramientas bloquean esa ruta.
- **El piloto.** La primera versión de los proyectos era muy fácil: todo salía 100 % (efecto techo), así que se hicieron más grandes y difíciles. También se probaron 5 modelos: los débiles dejaban de usar las herramientas y no servían para comparar.
- **Configuración.** Mismo modelo, temperatura 0, 30 llamadas, orden aleatorio con semilla y 3 repeticiones.
- **Gestión de la configuración.** Cada ejecución trabaja en su propio repositorio git y se guardan el diff, el log de cada llamada y el código final. Es reproducible.
- **Análisis.** Mediana por proyecto, prueba de Friedman y W de Kendall (con n = 6 bloques).
- **Su clip (Clip 1):** `check_projects.py` muestra que en cada proyecto el código base **falla** casi todas las pruebas ocultas (1–4 de 12) y la solución de referencia las pasa todas. Es la prueba de que el "examen" es real y discrimina.

**Preguntas probables:**
- *¿Por qué ocultar las pruebas?* Para que el agente no "estudie para el examen" (sobreajuste). Solo usa las visibles como retroalimentación.
- *¿Por qué Friedman y no ANOVA?* Por las medidas repetidas sobre los mismos proyectos, pocos datos (n = 6) y sin suponer normalidad.
- *¿Por qué la mediana de las repeticiones?* Para no inflar n con datos que no son independientes (pseudorreplicación).

### 3.4 Jeremy: Resultados (slides 10–12)

**Debe dominar los números:**

| | A1 | A2 | A3 | A4 |
|---|---|---|---|---|
| M1 (pruebas ocultas) | 100 % | 100 % | 100 % | 100 % |
| Tokens (mediana) | 51 k | **301 k** | 54 k | 85 k |
| Tiempo (mediana) | 26 s | **131 s** | 57 s | 75 s |
| Agotó el presupuesto | 2/18 | **10/18** | 4/18 | 5/18 |

- **Friedman.** Solo son significativos los tokens (p = 0,006, W = 0,70) y el tiempo (p = 0,002, W = 0,81). La complejidad no lo es (p = 0,57).
- **P6.** Todas las arquitecturas eliminaron la duplicación: pasó de **29,1 % a 0 %**.
- **Deuda técnica.** SonarQube no encontró deuda en ningún parche.
- **Quality gate propio** (M1 = 100 %, sin duplicación nueva y sin deuda nueva): lo pasan los 72 de 72.
- **Revisores.** Dieron veredicto en 18 de 36 ejecuciones y aprobaron 17. Sus 39 observaciones se reparten así: 15 sobre códigos HTTP, 8 de diseño, 8 de robustez, 3 de artefactos, 3 de pruebas faltantes y 2 de estilo. **Ninguna era un defecto funcional.**
- **Sus clips:** Clip 2, las 12 pruebas ocultas en verde sobre el código que dejó un agente en P6, y Clip 3, `eval.analyze` resumiendo las 72 ejecuciones (de ahí salen los números de la tabla de arriba) y la tabla de Friedman con p = 0,006 en tokens.

**Preguntas probables:**
- *¿Qué significa W = 0,81?* Que el efecto es grande: el orden de las arquitecturas por tiempo es muy consistente entre proyectos.
- *Si todo salió 100 %, ¿el experimento falló?* No. Es un resultado nulo válido: muestra que en estas condiciones más agentes no aportan calidad. Además, se intentó evitar con el piloto y la calibración.

### 3.5 Diego: Discusión, conclusiones y demo (slides 13–16)

**Debe dominar:**
- **Por qué A2 es la más cara.** Al seguir en la misma conversación, cada llamada reenvía todo el historial y el agente entra en un bucle de "reviso y vuelvo a terminar" hasta agotar el presupuesto. Además hizo parches más largos (110 líneas frente a 53) y sin ninguna mejora.
- **Por qué A3 es barata.** El revisor empieza con un contexto nuevo y corto: solo la tarea y el diff.
- **Por qué los revisores fallaron como filtro.** Usan el mismo modelo que el implementador (sesgo), su tope de 5 llamadas fue poco y, a diferencia de Fagan, **no hay moderador** que obligue a cerrar la revisión.
- **Lección de P6.** Un requisito explícito ("un único cálculo") mejoró la calidad interna más que añadir un revisor.
- **Recomendaciones para empresas:**
  - Empezar con un solo agente y buenas pruebas de aceptación.
  - Usar revisores solo si un solo agente falla.
  - Si hay revisor, que tenga contexto propio y presupuesto suficiente.
  - Evitar la autorrevisión en la misma conversación.
- **Limitaciones:**
  - Proyectos pequeños, con efecto techo.
  - Un solo modelo.
  - Por Dijkstra, el 100 % en pruebas no prueba la ausencia de defectos.
  - No se midieron el acoplamiento ni la cohesión.
- **Trabajo futuro:**
  - Repositorios reales de GitHub, al estilo SWE-bench, usando las pruebas del PR que arregló el issue.
  - Varios modelos.
  - Un revisor con otro modelo.

**Demo (unos 20 s dentro de sus 2 min):** el Clip 4, ya grabado (sección 6). Además graba los clips 1–3 y se los pasa a Angelo y Jeremy.

---

## 4. Guion del video: qué se muestra y qué se dice

Texto para decir en voz alta, slide por slide. No hace falta memorizarlo palabra por palabra, pero sí respetar las ideas y los números. **Cada bloque dura 2 minutos** (unos 250 palabras a ritmo normal); la columna *Tiempo* indica cuánto dedicar a cada slide. Ensayar con cronómetro.

Las filas marcadas con ▶ llevan un **clip de terminal** dentro de la slide: el clip se reproduce mientras se dice el texto (voz en off), no se espera a que termine para hablar.

### 4.1 Santiago (slides 1–3)

| Slide | Tiempo | Qué se muestra | Qué se dice |
|---|---|---|---|
| 1 | 0:15 | Título "Más agentes, ¿mejor código?", los 5 nombres, el curso, el logo de la UNMSM y, a un lado, la primera página del paper (`docs/capturas/paper_portada.png`) | "Buenos días. Somos Santiago, Piero, Angelo, Jeremy y Diego, y les vamos a presentar nuestro trabajo: una evaluación experimental de cuatro arquitecturas de agentes de inteligencia artificial en el mantenimiento de software." |
| 2 | 0:50 | "Los agentes de IA ya programan solos", con un ícono de robot y una terminal (o el recorte del log de un agente) | "Hoy existen agentes de IA que no solo sugieren código: abren el repositorio, leen archivos, escriben cambios y ejecutan las pruebas por sí solos. Trabajos como SWE-agent, MetaGPT o ChatDev proponen además poner varios agentes en equipo: uno programa, otro revisa y otro corrige, igual que un equipo humano. Pero aquí aparece la pregunta que motivó este trabajo: ¿poner más agentes realmente mejora la calidad del software, o solo hace que el proceso cueste más? Si una empresa va a adoptar esto, necesita saberlo." |
| 3 | 0:45 | La pregunta en una línea y tres tarjetas de colores: H1, H2 y H3 | "Nuestra pregunta fue: ¿cómo varían la corrección funcional, la complejidad, la duplicación y la deuda técnica entre cuatro arquitecturas de agentes? De ahí salen tres hipótesis. H1: el porcentaje de pruebas aprobadas cambia según la arquitectura. H2: al menos una métrica de mantenibilidad cambia. H3: el tiempo o el costo en tokens cambia. Es importante aclarar que no partimos asumiendo que más agentes sea mejor: queríamos medirlo. Piero les explica la base teórica." |

### 4.2 Piero (slides 4–5)

| Slide | Tiempo | Qué se muestra | Qué se dice |
|---|---|---|---|
| 4 | 1:00 | Tabla mini de ISO 25010: M1 → corrección funcional (externa); M2–M4 → mantenibilidad (interna) | "Para medir calidad nos basamos en la norma ISO/IEC 25010 en su versión 2023, que es la vigente. Distinguimos dos vistas. La calidad externa es la que se observa al ejecutar el programa: la medimos con M1, el porcentaje de pruebas de aceptación aprobadas, que corresponde a la corrección funcional. La calidad interna se observa en el código sin ejecutarlo: la medimos con tres métricas de mantenibilidad. M2 es la complejidad ciclomática de McCabe, es decir, cuántos caminos independientes tiene una función. M3 es el porcentaje de líneas duplicadas. M4 es la deuda técnica, que SonarQube calcula con el método SQALE como los minutos que tomaría corregir los problemas del código. La calidad en uso quedó fuera del alcance." |
| 5 | 1:00 | Diagrama de las 4 arquitecturas (`fig_arquitecturas.png`) con las etiquetas A2 = autorrevisión, A3 = revisión por pares, A4 = inspección de Fagan | "Lo más interesante es que cada arquitectura imita una práctica de revisión técnica del curso. A1 es la línea base: un solo agente que programa y entrega. A2 es una autorrevisión: el mismo agente revisa su propio trabajo. A3 es una revisión por pares: un segundo agente, que no puede editar, revisa el cambio con ojos nuevos. Y A4 se parece a la inspección de Fagan de 1976, con roles separados de autor, revisor y corrector. Las tareas, además, son de mantenimiento correctivo o perfectivo según la norma ISO/IEC/IEEE 14764. Angelo les cuenta cómo lo montamos." |

### 4.3 Angelo (slides 6–9)

| Slide | Tiempo | Qué se muestra | Qué se dice |
|---|---|---|---|
| 6 | 0:25 | Seis tarjetas P1–P6, cada una con su tarea en pocas palabras y la etiqueta correctivo o perfectivo | "Construimos seis APIs de inventarios en Python con FastAPI. Cada una tiene una tarea de mantenimiento escrita como historia de usuario, con cinco o seis criterios de aceptación. Por ejemplo: impedir que el stock quede negativo, o eliminar un cálculo duplicado." |
| 7 ▶ | 0:45 | "El agente nunca ve el examen". **Clip 1** (15 s): `check_projects.py` validando los 6 proyectos, con la columna "ocultas base 1/12 … referencia 17/17" y el final "6/6 [ok]" | "Para evaluar usamos 12 pruebas ocultas por proyecto. El agente se guía con pruebas visibles, pero lo evaluamos con un examen que nunca vio. Las diseñamos con particiones de equivalencia y valores límite, como un precio igual a cero o negativo, y cubren entre el 90 y el 98 % del código. Aquí lo verificamos en la terminal: el código original falla casi todo el examen, entre una y cuatro de doce, y la solución de referencia lo pasa completo. O sea, el examen sí mide si la tarea se resolvió." |
| 8 | 0:30 | Flujo de evaluación (`fig_pipeline.png`) y debajo: "72 ejecuciones · mismo modelo · temperatura 0 · 30 llamadas" | "Todas las arquitecturas tuvieron las mismas reglas: el mismo modelo, temperatura cero y un límite de 30 llamadas. En total, 72 ejecuciones. Cada una trabaja en su propia copia con git; luego corremos las pruebas ocultas, medimos complejidad con Radon y duplicación y deuda con SonarQube, y analizamos con la prueba de Friedman." |
| 9 | 0:20 | Flecha "v1 → v2": "v1: todo 100 % (efecto techo)" → "v2: más grande y difícil · 5 modelos probados" | "Antes de medir, calibramos. La primera versión era tan fácil que todo salía 100 %, así que hicimos los proyectos más difíciles y probamos cinco modelos. Jeremy les muestra los resultados." |

### 4.4 Jeremy (slides 10–12)

| Slide | Tiempo | Qué se muestra | Qué se dice |
|---|---|---|---|
| 10 ▶ | 0:40 | "Todas aprueban el 100 %". Primero el **Clip 2** (12 s): las 12 pruebas ocultas en verde y "12 passed" sobre el código de un agente; luego los diagramas de caja de M1 y M2 (`fig_m1_boxplot.png`, `fig_m2_boxplot.png`) | "Así se ve la evaluación de un parche: corremos el examen oculto sobre el código que dejó el agente y pasan las doce pruebas. Y eso pasó siempre: las cuatro arquitecturas aprobaron el 100 % de las pruebas ocultas en las 72 ejecuciones. En complejidad no hubo diferencias: Friedman dio p igual a 0,57. En el proyecto de reposición todas bajaron la duplicación de 29 % a 0 %, y SonarQube no encontró deuda en ningún parche. En calidad, empataron." |
| 11 ▶ | 0:45 | "La autorrevisión cuesta 6 veces más". Primero el **Clip 3** (15 s): `eval.analyze` resumiendo las 72 ejecuciones y la tabla de Friedman con p = 0,006; luego el gráfico de tokens (`fig_tokens_bar.png`) con la barra de A2 en rojo | "Este es nuestro script de análisis procesando las 72 ejecuciones. Donde sí hubo diferencias fue en el costo. Un agente solo gastó una mediana de 51 mil tokens. La autorrevisión gastó 301 mil: casi seis veces más. La revisión por pares gastó 54 mil, casi lo mismo que el agente solo. En tiempo, igual: A2 tardó 131 segundos frente a 26. Estas diferencias sí son significativas y con un efecto grande." |
| 12 | 0:35 | "Los revisores no encontraron defectos", con barras horizontales por tipo de observación: códigos HTTP 15, diseño 8, robustez 8, artefactos 3, pruebas faltantes 3, estilo 2 | "¿Y los revisores? Solo la mitad llegó a dar veredicto, y aprobaron 17 de 18 parches. Clasificamos sus 39 observaciones: casi todas eran sobre códigos HTTP, diseño o casos no especificados. Ninguna era un defecto real. El único rechazo fue por archivos temporales. Diego les explica qué significa esto." |

### 4.5 Diego (slides 13–16)

| Slide | Tiempo | Qué se muestra | Qué se dice |
|---|---|---|---|
| 13 | 0:30 | "¿Por qué A2 es tan cara?", con un diagrama de bola de nieve: cada llamada arrastra todo el historial anterior; al lado, A3 con un contexto corto | "¿Por qué la autorrevisión es tan cara? Porque revisa en la misma conversación: cada llamada reenvía todo el historial, que crece como una bola de nieve, y el agente entra en un bucle hasta agotar el presupuesto. El revisor de A3, en cambio, empieza con un contexto corto, por eso es barato." |
| 14 ▶ | 0:20 | **Clip 4** acelerado (unos 20 s): el implementador lee, escribe y prueba; el revisor revisa; al final "M1=100.0% (12/12)" | "Así se ve una ejecución real: el agente escribe el cambio, el revisor lo revisa y al final las 12 pruebas ocultas pasan." |
| 15 | 0:40 | "Recomendaciones para empresas", con tres íconos de check | "¿Qué recomendamos? Primero, empezar con un solo agente: en tareas acotadas ya alcanza el máximo. Segundo, invertir en pruebas y requisitos claros: un criterio explícito eliminó la duplicación mejor que cualquier revisor. Tercero, usar revisores solo si un agente falla, y evitar la autorrevisión. Y es accesible: los 72 experimentos costaron un dólar." |
| 16 | 0:30 | "Limitaciones y lo que sigue": proyectos pequeños · 1 modelo · → repositorios reales de GitHub; al final, "Más agentes ≠ más calidad" | "Como limitaciones: proyectos pequeños, un solo modelo, y, como decía Dijkstra, pasar las pruebas no demuestra que no haya defectos. Como siguiente paso proponemos repetirlo con repositorios reales de GitHub. Conclusión: más agentes no significa más calidad, pero sí más costo. Muchas gracias." |

---

## 5. Guion de la PPT

### 5.1 Guía de estilo
- **Formato:** 16:9, con fondo blanco o gris muy claro. **Máximo 3 viñetas por slide y 8 palabras por viñeta.** El detalle va en la voz, no en la slide.
- **Colores:** los mismos de los diagramas del paper, para que todo combine.
  - Azul `#CFE2F3` (implementador)
  - Naranja `#FCE5CD` (revisor)
  - Verde `#D9EAD3` (corrector)
  - Lila `#E6E0F3` (evaluación)
  - Texto gris oscuro `#333333` y acento rojo `#C0392B` solo para el hallazgo de A2.
- **Tipografía:** sans-serif (Calibri, Inter o Montserrat). Títulos de 32–40 pt y texto de 20 pt o más.
- **Estructura:** cada slide con un título en forma de **afirmación** ("A2 cuesta 6 veces más") y no de tema ("Resultados de costo").
- **Pie de slide:** el nombre de quien expone, pequeño y abajo a la derecha.
- **Imágenes en alta resolución:** todas están en el repo, a 300 dpi.

### 5.2 Slide por slide

| # | Expone | Título | Contenido en la slide | Imagen o recurso | Nota del orador |
|---|---|---|---|---|---|
| 1 | Santiago | *Más agentes, ¿mejor código?* (subtítulo: el título del paper) | Nombres de los 5 integrantes, curso, UNMSM | Logo UNMSM y la portada del paper (`docs/capturas/paper_portada.png`) | Presentar al equipo en 10 s. |
| 2 | Santiago | **Los agentes de IA ya programan solos** | • Leen, editan y prueban código • La tendencia: equipos de agentes • ¿Mejora la calidad o solo el costo? | Ícono de robot y terminal (o captura `docs/capturas/cap3_trayectoria.png` recortada) | Gancho: "¿pondrías 3 agentes si con 1 basta?" |
| 3 | Santiago | **Nuestra pregunta y 3 hipótesis** | Pregunta en 1 línea; H1 corrección, H2 mantenibilidad, H3 costo | Tres tarjetas de colores | Aclarar que no se asumió que más agentes fuera mejor. |
| 4 | Piero | **Calidad externa e interna (ISO 25010)** | Tabla mini: M1 → corrección funcional; M2–M4 → mantenibilidad | Tabla I del paper redibujada | Externa = se ve ejecutando; interna = se ve en el código. |
| 5 | Piero | **Cada arquitectura imita una revisión clásica** | A2 = autorrevisión · A3 = revisión por pares · A4 = inspección de Fagan | `results/figures/fig_arquitecturas.png` | Punto fuerte del sílabo: Fagan 1976 con roles separados. |
| 6 | Angelo | **6 APIs de inventarios, 1 tarea cada una** | Tarjetas P1–P6 con su tarea en 4 palabras y si es correctivo o perfectivo | Tabla II del paper en tarjetas | Mencionar los 137–187 líneas y las 12 pruebas ocultas. |
| 7 | Angelo | **El agente nunca ve el examen** | • 12 pruebas ocultas por proyecto • Particiones y valores límite • Cobertura del 90–98 % | ▶ **Clip 1** a la derecha (respaldo: `docs/capturas/cap2_check_projects.png`) | Ejemplo: precio = 0 y precio = −1 (valor límite). |
| 8 | Angelo | **Mismas reglas para todos** | 72 ejecuciones · mismo modelo · temperatura 0 · 30 llamadas | `results/figures/fig_pipeline.png` | Explicar el flujo de izquierda a derecha. |
| 9 | Angelo | **El piloto nos obligó a subir la dificultad** | v1: todo 100 % (efecto techo) → v2 más grande · 5 modelos probados | Flecha "v1 → v2" | Muestra rigor: se calibró antes de medir. |
| 10 | Jeremy | **Todas aprueban el 100 %** | M1 = 100 % en las 72 · complejidad igual (p = 0,57) | ▶ **Clip 2** (respaldo: `docs/capturas/cap5_pruebas_ocultas.png`) y luego `fig_m1_boxplot.png` y `fig_m2_boxplot.png` (animación "aparecer") | Resultado nulo, pero válido. |
| 11 | Jeremy | **La autorrevisión cuesta 6 veces más** | 51k · **301k** · 54k · 85k tokens · p = 0,006 | ▶ **Clip 3** (respaldo: `docs/capturas/cap8_analyze.png`) y luego `fig_tokens_bar.png` con la barra A2 resaltada en rojo | **Es el slide estrella.** Hacer una pausa aquí. |
| 12 | Jeremy | **Los revisores no encontraron defectos** | 18/36 dieron veredicto · 17 aprobaron · 0 defectos reales | Tabla VIII como gráfico de barras horizontal (15, 8, 8, 3, 3, 2) | "Revisaban, pero no encontraban nada que arreglar." |
| 13 | Diego | **¿Por qué A2 es tan cara?** | Misma conversación → todo el historial se reenvía → bucle | Diagrama: bola de nieve de contexto | Comparar con A3: contexto nuevo y corto, barato. |
| 14 | Diego | **Demo: un agente trabajando** | (sin texto) | ▶ **Clip 4** a pantalla completa (respaldo: `docs/capturas/cap3_trayectoria.png`) | Ver la sección 6. |
| 15 | Diego | **Recomendaciones para empresas** | • Empieza con 1 agente • Invierte en pruebas de aceptación • Revisor solo si 1 agente falla | Íconos de check | Mencionar que todo costó alrededor de US$ 1. |
| 16 | Diego | **Limitaciones y lo que sigue** | Proyectos pequeños · 1 modelo · → repositorios reales de GitHub | — | Cerrar: "Más agentes no es más calidad." Preguntas. |

**Cómo insertar los clips:** en PowerPoint, *Insertar → Vídeo → Este dispositivo*, con **Reproducir automáticamente** y sin sonido. El clip ocupa la mitad derecha de la slide (o toda la slide en la 14) y el título queda visible. Si un clip falla, se usa la captura de respaldo indicada.

**Slides de respaldo** (al final, por si preguntan): la Tabla VI de Friedman completa, la Tabla III de configuración, la matriz de trazabilidad de un proyecto (`docs/paper/trazabilidad_y_pruebas.md`) y el dashboard de SonarQube de P6.

---

## 6. Clips del proyecto corriendo (los graba Diego)

Son 4 clips cortos de terminal que se insertan dentro de las slides. Se graban una vez, se aceleran si hace falta y se recortan a la duración indicada.

**Antes de grabar:**
- Terminal a pantalla completa, tema oscuro, fuente de 18 pt o más, y la ventana limpia (`clear` antes de cada toma).
- Entorno activo: `source .venv/bin/activate` (y para el Clip 4, `.env` con la API key y Docker con SonarQube encendido).
- Grabar con OBS o con la grabadora de Windows (Win+Alt+R). Exportar en 1080p, **sin audio** (la voz la pone quien expone).

### 6.1 Resumen

| Clip | Slide | Expone | Duración final | Qué tiene que verse sí o sí |
|---|---|---|---|---|
| 1 | 7 | Angelo | 15 s | La tabla de los 6 proyectos: "ocultas base 1/12 … referencia 17/17" y "Resultado: 6/6 [ok]" |
| 2 | 10 | Jeremy | 12 s | Las 12 pruebas ocultas en `PASSED` y la línea final "12 passed" |
| 3 | 11 | Jeremy | 15 s | La tabla de tokens (A2 ≈ 272 mil de entrada frente a 47 mil de A1) y la tabla de Friedman con "Tokens totales … 0.006" |
| 4 | 14 | Diego | 20 s | `[implementer #…]` con `read_file`, `write_file`, `run_tests`; luego `[reviewer #…]`; al final "M1=100.0% (12/12)" |

### 6.2 Clip 1: el examen es real (slide 7, Angelo)

```bash
clear
python scripts/check_projects.py
```

- Tarda unos 35 s: acelerar ×2 o ×3 y dejar quieta la tabla final 3–4 s.
- No llama a la IA ni cuesta nada.
- Se ve que el código original de cada proyecto pasa sus pruebas visibles pero **falla las ocultas** (1–4 de 12), y la solución de referencia las pasa todas.

### 6.3 Clip 2: las 12 pruebas ocultas pasando (slide 10, Jeremy)

Corre el examen oculto sobre el código final que dejó el agente A1 en P6 (corrida oficial, ya está en el repo). Se hace en una carpeta temporal para no mezclar las pruebas ocultas con nada:

```bash
DEMO=$(mktemp -d)
cp -r results/runs/A1_P6_reposicion_r1/final/. "$DEMO"
cp -r projects/P6_reposicion/hidden_tests "$DEMO"/
cd "$DEMO" && clear
python -m pytest hidden_tests -v -p no:warnings -p no:cacheprovider
cd -
```

- Tarda menos de 1 s: no hace falta acelerar. Dejar la pantalla quieta 3 s al final en "12 passed".
- No llama a la IA ni cuesta nada.

### 6.4 Clip 3: el análisis de las 72 ejecuciones (slide 11, Jeremy)

```bash
clear
python -m eval.analyze
cat results/tables/friedman.md
git status --short   # debe salir vacío: el análisis no cambia nada versionado
```

- Tarda unos segundos. Hacer zoom o pausa sobre la fila de **A2** en la tabla de tokens y sobre la fila **"Tokens totales … 0.006"** de Friedman.
- No llama a la IA ni cuesta nada.

### 6.5 Clip 4: un agente trabajando (slide 14, Diego), **ya grabado**

```bash
clear
python -m agents.run --arch A4 --project P6_reposicion --rep 0
python -m eval.evaluate results/runs/A4_P6_reposicion_r0
git checkout results/results.csv   # al terminar, para no subir la fila de la demo
```

- Usar **`--rep 0` siempre**: el análisis ignora la repetición 0, así que la demo no contamina los resultados oficiales.
- Cuesta unos centavos y tarda alrededor de 1 min: acelerar a unos 20 s.
- **Plan B:** si se quiere mostrar un rechazo del revisor, usar el log real de la corrida oficial, `results/logs/A4_P2_existencias_r3.log` (captura en `docs/capturas/cap3_trayectoria.png`, con la línea `submit_review({"approved": false…` en rojo).

### 6.6 Opcional: SonarQube en el navegador (slide 10, como respaldo)

Si sobra tiempo o el profesor pregunta por la calidad interna:
- Base de P6, con 29,1 % de duplicación: `http://localhost:9000/component_measures?id=base_P6_reposicion&metric=duplicated_lines_density`
- Parche de A1, con 0 %: `http://localhost:9000/component_measures?id=A1_P6_reposicion_r1&metric=duplicated_lines_density`
- En la vista **Code** de la base se ven resaltados los bloques duplicados.

### 6.7 Regenerar imágenes si se necesitan

- `python scripts/render_capturas.py`: capturas de terminal en `docs/capturas/` (sirven de respaldo de cada clip).
- `python scripts/diagramas.py`: diagramas de arquitecturas y del flujo.

---

## 7. Momentos clave para que la exposición impacte

1. **El dato estrella:** "La autorrevisión gasta **6 veces más** y no mejora nada." Va en un slide solo, con el número grande en rojo.
2. **La paradoja de los revisores:** "Revisaron 18 parches, aprobaron 17 y no encontraron **ningún** defecto real."
3. **El examen oculto:** explicarlo como "el agente estudia con las pruebas visibles, pero lo evaluamos con un examen que nunca vio".
4. **La conexión con el curso:** "Cada arquitectura es una práctica de revisión del sílabo hecha por IA: autorrevisión, revisión por pares e inspección de Fagan."
5. **El costo total:** "72 experimentos por US$ 1." Muestra que es replicable por cualquier equipo.
6. **La honestidad científica:** "Nos salió todo 100 %. Por eso subimos la dificultad y probamos 5 modelos antes de concluir." Los profesores valoran mucho esto.
7. **El proyecto existe y corre:** los clips de terminal demuestran que no es solo un documento; cada número del paper sale de un script que se puede volver a ejecutar.

