Evaluación experimental de cuatro arquitecturas de agentes de IA en el mantenimiento de seis proyectos REST de inventarios

[Autores: nombres y apellidos de los integrantes]

Facultad de Ingeniería de Sistemas e Informática, Universidad Nacional Mayor de San Marcos, Lima, Perú

[Correos institucionales de los autores]

Página 

**Resumen—Este artículo presenta el diseño de una evaluación experimental para comparar cuatro arquitecturas de agentes de inteligencia artificial (IA) durante el mantenimiento de proyectos de software. El estudio se delimita a seis pequeños proyectos REST de gestión de inventarios desarrollados con Python y FastAPI. Se proponen cuatro condiciones: agente único directo, agente único con autorrevisión, dos agentes con revisión cruzada y tres agentes con desarrollo, revisión y corrección. Cada arquitectura ejecutará una tarea de mantenimiento por proyecto en tres repeticiones, para un total previsto de 72 trayectorias. ISO/IEC 25010:2023 orientará la selección de indicadores de corrección funcional y mantenibilidad: porcentaje de pruebas independientes aprobadas, complejidad ciclomática de funciones modificadas, duplicación de líneas y esfuerzo estimado de remediación. Se registrarán adicionalmente tiempo y uso de tokens. Se definen tres hipótesis sobre desempeño funcional, mantenibilidad y costo operativo; el análisis considerará el proyecto como unidad de comparación y las repeticiones como mediciones anidadas. El aporte esperado es un protocolo reproducible y criterios para apoyar pilotos de adopción en equipos empresariales. En esta etapa no se han realizado experimentos y no se presentan hallazgos.**

***Palabras clave—calidad de software; agentes de inteligencia artificial; sistemas multiagente; mantenibilidad; ISO/IEC 25010; evaluación experimental.***
1. # **INTRODUCCIÓN**
   Los agentes basados en modelos de lenguaje pueden navegar repositorios, editar archivos y ejecutar pruebas. SWE-bench [1] y SWE-agent [2] muestran que la evaluación debe acercarse a tareas de ingeniería de software y entornos de ejecución, en lugar de limitarse a fragmentos aislados de código. En paralelo, propuestas de colaboración por roles, como MetaGPT [3] y ChatDev [4], han motivado el uso de flujos multiagente. Sin embargo, la mejora en la resolución de tareas no equivale necesariamente a una mejora en la mantenibilidad del producto ni justifica por sí misma una mayor complejidad operativa.

   En empresas que mantienen servicios de inventarios, las modificaciones deben cumplir reglas de negocio, evitar regresiones y facilitar cambios posteriores. Este estudio propone comparar cuatro configuraciones de agentes sobre seis proyectos pequeños y controlados de API REST. Se evaluarán resultados funcionales y atributos de mantenibilidad mediante indicadores explícitos, con ISO/IEC 25010:2023 como referencia conceptual [5]. El objetivo no es certificar conformidad ISO ni extrapolar automáticamente los resultados a grandes corporaciones.
1. # **MARCO TEÓRICO Y ANTECEDENTES**
   1. ## *Calidad del producto y deuda técnica*
ISO/IEC 25010:2023 establece un modelo de calidad de producto con nueve características y subcaracterísticas útiles para especificación y evaluación [5]. En este trabajo se seleccionan adecuación funcional —operacionalizada mediante pruebas de aceptación— y mantenibilidad, aproximada por indicadores estáticos. La deuda técnica no puede inferirse en toda su amplitud a partir de un único analizador: el esfuerzo de remediación reportado por SonarQube corresponde a incidencias reconocidas por sus reglas, no al costo económico efectivo de mantenimiento [6].

Una revisión multivocal sobre deuda técnica en desarrollo asistido por modelos de lenguaje identifica riesgos asociados con código, diseño y documentación, y destaca las limitaciones de las métricas disponibles [7]. Esta literatura justifica estudiar conjuntamente cumplimiento funcional y señales de mantenibilidad, sin afirmar una relación causal con costos empresariales de largo plazo.
1. ## *Arquitecturas de agentes para ingeniería de software*
Un agente único ejecuta un ciclo de interpretación, edición y comprobación, mientras que los sistemas multiagente distribuyen etapas entre roles especializados. He, Treude y Lo [8] sintetizan aplicaciones y desafíos de estos sistemas en ingeniería de software; MetaGPT [3] y ChatDev [4] describen diseños basados en coordinación entre roles. La comparación propuesta busca aislar, dentro de lo posible, el efecto de la organización del trabajo manteniendo constante el modelo base, el repositorio y los permisos de ejecución.
1. ## *Evidencia comparativa y salvedad bibliográfica*
Yu et al. [9] describen una comparación controlada entre un agente y múltiples agentes sobre problemas de programación, con atención a corrección, complejidad y tiempo. No obstante, la fuente pública consultada identifica ese trabajo como manuscrito enviado a una revista; no se ha confirmado aquí una publicación revisada por pares. Además, sus tareas de estilo LeetCode difieren de tareas de mantenimiento de repositorios, por lo que la referencia se emplea como antecedente preliminar, no como prueba concluyente de superioridad de una arquitectura.
1. # **PROBLEMA, OBJETIVOS E HIPÓTESIS**
   1. ## *Problema y pregunta de investigación*
No está suficientemente delimitado para el caso considerado si aumentar el número de agentes mejora la calidad del código modificado en tareas de mantenimiento de servicios REST, y si eventuales mejoras se acompañan de un mayor esfuerzo operativo. Pregunta: ¿cómo varían la corrección funcional, la complejidad ciclomática, la duplicación de código y la deuda técnica estimada entre cuatro arquitecturas de agentes de IA, aplicadas a seis proyectos de inventarios con condiciones controladas?
1. ## *Objetivo general y objetivos específicos*
Objetivo general: comparar experimentalmente cuatro arquitecturas de agentes de IA en tareas de mantenimiento de seis proyectos REST Python/FastAPI, mediante indicadores de adecuación funcional y mantenibilidad inspirados en ISO/IEC 25010:2023. Objetivos específicos: (1) construir proyectos y tareas reproducibles; (2) fijar cuatro condiciones, modelo y presupuestos; (3) evaluar parches con pruebas ocultas y análisis estático; (4) contrastar resultados por proyecto y documentar tiempos, tokens y limitaciones para orientar pilotos empresariales.
1. ## *Hipótesis contrastables*
H1 (funcional): el porcentaje de pruebas independientes aprobadas difiere entre al menos dos de las cuatro arquitecturas. H2 (mantenibilidad): al menos una de las métricas predefinidas —complejidad, duplicación o esfuerzo de remediación— difiere entre arquitecturas. H3 (eficiencia): el tiempo total de ejecución o los tokens consumidos difieren entre las cuatro arquitecturas. Las hipótesis no presuponen superioridad multiagente; se contrastarán de forma exploratoria y se reportarán resultados nulos.
1. # **METODOLOGÍA PROPUESTA**
   1. ## *Diseño, escenario y unidad de análisis*
Se propone un experimento cuantitativo, de medidas repetidas por proyecto, con cuatro condiciones y seis bloques de proyecto. Cada bloque es un repositorio independiente y pequeño de Python/FastAPI, relacionado con un proceso de inventarios: P1 catálogo, P2 existencias, P3 movimientos, P4 reservas, P5 auditoría de ajustes y P6 alertas de reposición. Cada repositorio contará con una tarea de mantenimiento correctivo o perfectivo, una versión base congelada, requisitos equivalentes en claridad y un conjunto de pruebas de aceptación independientes. La composición y dificultad de los proyectos deberán validarse en un piloto previo.
1. ## *Arquitecturas y trayectorias*
A1: agente único que implementa y entrega el cambio con herramientas permitidas; A2: agente único con etapa explícita de autorrevisión y corrección; A3: dos agentes, implementador y revisor, con una devolución estructurada; A4: tres agentes, implementador, revisor y corrector, con una ronda de corrección. Cada condición se repetirá tres veces sobre cada uno de los seis proyectos desde el mismo commit inicial. En consecuencia, 4 arquitecturas × 6 proyectos × 3 repeticiones = 72 trayectorias planificadas. Una trayectoria es una ejecución completa que produce un parche o un fallo documentado; no equivale a un proyecto independiente.

El modelo de lenguaje, versión de API, orquestador, límites de tokens, número máximo de invocaciones, temperatura, herramientas y versiones del entorno se elegirán antes de iniciar y quedarán registrados. Los cuatro esquemas tendrán el mismo presupuesto máximo de recursos y acceso a las mismas pruebas visibles; las pruebas de aceptación finales permanecerán ocultas. El orden de las condiciones se aleatorizará por proyecto, y no se transmitirán parches entre ejecuciones.
1. ## *Instrumentos y métricas operacionales*
M1 — Corrección funcional (%): 100 × pruebas independientes aprobadas / pruebas independientes ejecutadas. Se medirá con pytest y el TestClient de FastAPI [10], [11]; las pruebas deberán ser estables y ejecutadas en un entorno aislado. El número y contenido de pruebas serán iguales para las cuatro condiciones de cada proyecto.

M2 — Complejidad ciclomática: complejidad media de las funciones añadidas o modificadas, obtenida con Radon [12]. Se registrarán también el número de funciones y la variación frente al código base; su interpretación se contextualizará por tamaño del parche.

M3 — Duplicación (%): porcentaje de líneas duplicadas reportado por SonarQube, principalmente sobre código nuevo o modificado cuando la herramienta lo permita [6]. Se reportarán además las líneas afectadas y los casos con valor cero, considerando que su detección requiere bloques mínimos.

M4 — Deuda técnica estimada (min): esfuerzo de remediación de nuevas incidencias de mantenibilidad según SonarQube [6]. Se informará el valor absoluto y las líneas nuevas/modificadas, sin confundir esta estimación con costo monetario ni con deuda técnica total.

Variables complementarias, fuera de las cuatro métricas principales de producto: duración total (s), tokens de entrada y salida y número de llamadas al modelo. Servirán para H3 y para describir eficiencia del proceso, no para construir un índice único de calidad.
1. ## *Procedimiento de recolección*
Fase 1: preparar repositorios, historias de usuario, pruebas públicas y pruebas de aceptación ocultas. Fase 2: calibrar una tarea piloto excluida del análisis principal y verificar las cuatro configuraciones. Fase 3: ejecutar las 72 trayectorias desde contenedores o entornos limpios, guardando commit inicial/final, diff, logs, errores, tokens y tiempo. Fase 4: ejecutar las pruebas ocultas y analizar todos los parches con las mismas versiones y reglas de Radon/SonarQube. Fase 5: inspeccionar manualmente una muestra de alertas y documentar cualquier fallo de instrumentación.
1. ## *Plan de análisis y validez*
La comparación principal utilizará el proyecto como bloque (n = 6): se resumirán las tres ejecuciones por arquitectura y proyecto antes de contrastar condiciones, evitando pseudorreplicación. Se informarán medianas, rangos, diferencias por bloque y tamaños de efecto; una prueba de Friedman podría emplearse solo como exploración dada la baja potencia. H2 se interpretará por indicador, con advertencia sobre comparaciones múltiples. Se predefinirán reglas para parches que no compilan, métricas no calculables y ejecuciones truncadas, manteniendo esos casos en el análisis de corrección funcional.

Amenazas a la validez: seis proyectos pequeños y del mismo dominio limitan la generalización; diferencias de prompts y número de turnos pueden confundir arquitectura y presupuesto; la variabilidad del modelo y las reglas de análisis estático afectan las medidas. Se mitigarán mediante condiciones documentadas, presupuestos equiparables, contenedores, pruebas ocultas, análisis por bloques y revisión manual. Una eventual adopción empresarial requerirá validación adicional con repositorios reales, seguridad, gobernanza y costos de mantenimiento longitudinales.
1. # **RESULTADOS — PENDIENTE**
   No se han ejecutado las 72 trayectorias. En la versión final se presentarán tablas descriptivas por arquitectura y proyecto, resultados de las cuatro métricas y las variables complementarias. No se incluyen cifras observadas ni gráficos de resultados en este avance.
1. # **DISCUSIÓN — PENDIENTE**
   La discusión se completará después de analizar los datos y contrastarlos con la bibliografía. Se evaluará si las diferencias observadas son técnicamente relevantes, si compensan el costo operativo y qué amenazas limitan la transferencia a empresas.
1. # **CONCLUSIONES — PENDIENTE**
   No corresponde formular conclusiones empíricas antes de ejecutar el experimento. La conclusión final se redactará únicamente a partir de los hallazgos y sus límites.
1. # **ESTADO DEL AVANCE**
   TABLA I. ESTADO DEL ESTUDIO (8 DE NOVIEMBRE DE 2026)

   |**DEFINIDO / HECHO**|**PENDIENTE / POR VALIDAR**|
   | :-: | :-: |
   |Pregunta, objetivos e H1–H3|Validar alcance con docente|
   |4 arquitecturas; 6 proyectos; 72 ejecuciones|Construir repositorios y agentes|
   |4 métricas + tiempo y tokens|Fijar versiones, reglas y presupuesto|
   |Marco ISO y bibliografía verificada|Piloto, recolección y análisis|
1. # **REFERENCIAS**
[1] C. E. Jimenez, J. Yang, A. Wettig, S. Yao, K. Pei, O. Press y K. Narasimhan, “SWE-bench: Can language models resolve real-world GitHub issues?,” en Proc. ICLR, 2024. Disponible: https://openreview.net/forum?id=VTF8yNQM66

[2] J. Yang, C. E. Jimenez, A. Wettig, K. Lieret, S. Yao, K. Narasimhan y O. Press, “SWE-agent: Agent-computer interfaces enable automated software engineering,” en Advances in Neural Information Processing Systems, vol. 37, 2024.

[3] S. Hong et al., “MetaGPT: Meta programming for a multi-agent collaborative framework,” en Proc. ICLR, 2024. Disponible: https://proceedings.iclr.cc/

[4] C. Qian et al., “ChatDev: Communicative agents for software development,” en Proc. 62nd Annual Meeting of the ACL, 2024, pp. 15174–15186, doi: 10.18653/v1/2024.acl-long.810.

[5] ISO/IEC, ISO/IEC 25010:2023, Systems and software engineering — SQuaRE — Product quality model, 2.ª ed., nov. 2023. Disponible: https://www.iso.org/standard/78176.html

[6] SonarSource, “Understanding measures and metrics,” SonarQube Server Documentation, 2026. Disponible: https://docs.sonarsource.com/sonarqube-server/user-guide/code-metrics/metrics-definition

[7] R. Ehsani, S. Rawal, Y. Cai y P. Chatterjee, “Faster code, deeper debt? A multivocal literature review on technical debt and its early signs in LLM-assisted software development,” ACM Transactions on Software Engineering and Methodology, 2026, doi: 10.1145/3820165.

[8] J. He, C. Treude y D. Lo, “LLM-based multi-agent systems for software engineering: Literature review, vision, and the road ahead,” ACM Transactions on Software Engineering and Methodology, vol. 34, núm. 5, art. 124, 2025, doi: 10.1145/3712003.

[9] L. Yu, E. Alégroth, P. Chatzipetrou y T. Gorschek, “Single-agent versus multi-agent LLM systems for automated programming: A controlled experiment in software engineering,” manuscrito enviado a ACM TOSEM, 2025; estado de publicación revisada por pares no confirmado. Disponible: https://liang-y-yu.github.io/publication/2025-10-01-paper-title-number-10

[10] FastAPI, “Testing,” documentación oficial. Disponible: https://fastapi.tiangolo.com/tutorial/testing/

[11] pytest Development Team, “Get started,” pytest Documentation. Disponible: https://docs.pytest.org/en/stable/getting-started.html

[12] Radon Contributors, “Using radon programmatically — Cyclomatic complexity,” Radon Documentation, v. 6.0.1. Disponible: https://radon.readthedocs.io/en/stable/api.html
