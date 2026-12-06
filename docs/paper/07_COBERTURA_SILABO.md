# 07 — Cobertura del sílabo en el paper

Cruce entre los temas del sílabo de **Calidad de Software 2026** (UNMSM) y el avance del paper
*"Evaluación experimental de cuatro arquitecturas de agentes de IA en el mantenimiento de seis proyectos REST de inventarios"*.

**Leyenda:** ✅ ya está · ⚠️ está a medias y hay que completarlo · ❌ falta y hace falta · ➖ no va con el paper (dejarlo fuera o solo nombrarlo)

---

## Unidad I: Fundamentos y modelos de calidad

| Sem | Tema del sílabo | Estado | Comentario y qué agregar |
|---|---|---|---|
| 1 | Definiciones de calidad (Crosby, Juran, ISO 25010) | ⚠️ | Solo aparece ISO 25010. Basta con una frase con una definición clásica en el marco teórico. |
| 1 | **Calidad interna, externa y en uso** | ❌ | Es clave para el diseño y no se menciona. M1 (pruebas ocultas) mide **calidad externa**. M2–M4 (análisis estático) miden **calidad interna**. La calidad en uso queda fuera de alcance y conviene decirlo. |
| 1 | Costo de la no-calidad | ➖/opcional | Se puede unir con la deuda técnica en una línea. No es obligatorio. |
| 1 | Casos de fallas (Therac-25, Ariane 5, CrowdStrike…) | ➖ | No va. |
| 2 | **ISO/IEC 25010: características y subcaracterísticas** | ⚠️ | Se citan adecuación funcional y mantenibilidad, pero no se baja a las subcaracterísticas. Falta una **tabla de mapeo**: M1 → corrección funcional · M2 → analizabilidad y capacidad de prueba · M3 → reusabilidad y modularidad · M4 → modificabilidad. Ojo: el sílabo enseña la versión **2011 (8 características)** y el paper usa la **2023 (9)**. Agregar una frase que justifique esa elección. |
| 2 | McCall / Boehm | ➖/opcional | A lo mucho una línea de antecedente histórico. |
| 2 | ISO/IEC 25012 (calidad de datos) | ➖ | No va. |
| 3 | **SQA vs. QC** | ⚠️ | Hay que ubicar el estudio: es **control de calidad del producto** (evaluación de parches). Los agentes revisores hacen una función de aseguramiento automatizado. Basta con un párrafo corto. |
| 3 | ISO/IEC 12207 (ciclo de vida) | ⚠️ | Se usa "mantenimiento correctivo o perfectivo" sin fuente. Citar el proceso de mantenimiento de 12207 y su norma derivada **ISO/IEC/IEEE 14764**, que es la que define esos tipos de mantenimiento. |
| 3 | ISO 9001, IEEE 730 (SQAP), cultura de calidad | ➖ | No va: no hay plan SQA ni organización. |
| 4 | CMMI, SCAMPI, MoProSoft, MPS.Br, COMPETISOFT | ➖ | No va: es madurez de procesos y el paper evalúa producto. |

## Unidad II: Requisitos, métricas y revisiones

| Sem | Tema del sílabo | Estado | Comentario y qué agregar |
|---|---|---|---|
| 5 | Requisitos funcionales/no funcionales, verificabilidad | ✅ | Las historias de usuario con criterios de aceptación en cada `TASK.md` lo cubren. |
| 5 | **Trazabilidad requisito–prueba** | ❌ | Es fácil de agregar y los datos ya existen. Armar una matriz criterio de aceptación → prueba oculta para P1–P6 (son 7–8 pruebas por proyecto y `03_PROYECTOS.md` ya las lista por criterio). Sostiene la validez de M1. |
| 5 | IEEE 830 / ISO 29148 | ➖/opcional | Una cita si se habla de "requisitos equivalentes en claridad". |
| 6 | **Complejidad ciclomática (McCabe)** | ⚠️ | Se usa (M2 con Radon), pero **falta citar a McCabe (1976)** y dar la definición V(G) = E − N + 2P. Hoy solo se cita la documentación de Radon. |
| 6 | **Deuda técnica** | ✅/⚠️ | Está bien tratada con SonarQube y Ehsani et al. Conviene nombrar el método **SQALE**, que es lo que mide `sqale_index`. |
| 6 | LOC | ⚠️ | Ya se miden `lines_added/removed` y `ncloc`. Presentarlo como variable de contexto (tamaño del parche). |
| 6 | Acoplamiento / cohesión | ⚠️ | No se mide. Va en **limitaciones** (son mantenibilidad que no se captura). |
| 6 | Métricas ágiles (velocity) y DORA | ➖ | No va. |
| 6 | Analizadores estáticos asistidos por IA | ➖/opcional | Una mención como trabajo futuro. |
| 7 | **Revisiones técnicas: peer review, walkthrough, inspección de Fagan, roles autor/revisor/moderador, checklists** | ❌ **(el hueco más grande)** | Es el sustento teórico directo de A2–A4 y el paper no lo menciona. A2 es una **autorrevisión (desk check)**. A3 es una **revisión por pares** (autor → revisor). A4 se parece a una **inspección con roles separados** (autor, revisor, corrector). Los prompts (`agents/prompts.py`) ya traen un checklist (casos borde, códigos HTTP, validaciones, regresiones, duplicación). Citar a Fagan (1976) y agregar una subsección en el marco teórico. En la discusión se pueden analizar los `issues` del revisor (cuántos encontró y de qué tipo) como "defectos detectados en revisión". |

## Unidad III: Pruebas

| Sem | Tema del sílabo | Estado | Comentario y qué agregar |
|---|---|---|---|
| 9 | **Niveles de prueba y principios (Dijkstra)** | ⚠️ | Hay que decir qué nivel son las pruebas: **aceptación/sistema a nivel de API** con TestClient. Agregar el principio de Dijkstra como amenaza a la validez: un M1 de 100 % no prueba que no haya defectos, solo que pasan los casos diseñados. |
| 9 | Modelo en V | ➖/opcional | No hace falta. |
| 10 | **Caja negra: particiones de equivalencia y valores límite** | ❌ | Las pruebas ocultas **ya las usan** (p. ej. en P1: `price = 0` y negativo son valores límite, y SKU en mayúsculas/minúsculas son particiones), pero el paper no describe cómo se diseñaron. Agregar un párrafo de "diseño de las pruebas ocultas". |
| 10 | Caja blanca, cobertura y criterio de suficiencia | ⚠️ recomendado | Medir la cobertura de las pruebas ocultas sobre `_reference` con `pytest --cov` es barato y justifica que la suite es suficiente. |
| 11 | Rendimiento, seguridad OWASP, usabilidad WCAG | ➖ | Fuera de alcance. Solo nombrar la seguridad en limitaciones (ya está insinuada). |
| 12 | TDD, pirámide de pruebas, mocks | ➖/⚠️ | TDD no va. Sí conviene comentar que el agente usa las **pruebas visibles como oráculo** de retroalimentación (`run_tests`) y que existe riesgo de sobreajuste a ellas. Por eso las pruebas de evaluación son ocultas. |
| 12 | Pruebas generadas por GenAI, self-healing | ➖/opcional | Trabajo futuro. |

## Unidad IV: DevOps, defectos, agilidad y tendencias

| Sem | Tema del sílabo | Estado | Comentario y qué agregar |
|---|---|---|---|
| 13 | **Quality gates / CI** | ⚠️ recomendado | El pipeline de evaluación funciona como un quality gate automático. Un resultado extra fácil: el % de parches que pasarían el gate "Sonar way" por arquitectura. Une el paper con el sílabo sin trabajo nuevo de infraestructura. |
| 13 | Shift-left | ⚠️ opcional | Los revisores agénticos son revisión temprana, así que encaja en una línea de la discusión. |
| 13 | DORA, DevSecOps, SBOM, GitHub Actions | ➖ | No va. |
| 14 | **Gestión de configuración / control de versiones** | ⚠️ | Ya se hace (git por trayectoria, base congelada, `patch.diff`, versiones fijadas, semilla 2026), pero hay que nombrarlo como *gestión de la configuración para reproducibilidad*. |
| 14 | Ciclo de vida del defecto, severidad, bug tracking | ➖/opcional | Solo si se clasifican los issues del revisor (ver semana 7). |
| 15 | **Calidad en ágil: DoR/DoD, Scrum, Kanban, retrospectivas, rol QA** | ➖ | **No va.** Las historias de usuario ya quedan cubiertas en la semana 5 sin entrar en ágil. |
| 15 | Auditoría de calidad, ISTQB, CSQE | ➖ | No va. A lo mucho usar el glosario ISTQB para los términos de prueba. |
| 15 | **Tendencias 2030: IA aplicada a QA, calidad de sistemas basados en IA** | ⚠️ | Es justo el tema del paper y no está enlazado. Agregar una frase en la introducción que lo ubique como "IA aplicada al mantenimiento y aseguramiento de la calidad". El perfil de egreso del sílabo menciona explícitamente "sistemas apoyados en IA". |

---

## Lo que hay que agregar sí o sí (por prioridad)

1. **Revisiones técnicas / Fagan (semana 7):** subsección en el marco teórico que conecte A2–A4 con la autorrevisión, la revisión por pares y la inspección por roles. Es lo que más justifica el diseño de las arquitecturas.
2. **Mapeo de M1–M4 a las subcaracterísticas de ISO 25010** más la distinción calidad interna/externa (semanas 1–2). Es una tabla corta.
3. **Diseño de las pruebas ocultas** con particiones y valores límite, más una **matriz de trazabilidad** criterio → prueba (semanas 5 y 10).
4. **Citas que faltan:** McCabe (1976), Fagan (1976), ISO/IEC/IEEE 14764 (mantenimiento) y, opcionalmente, Kan (2002) o Pressman, que están en la bibliografía del sílabo.
5. **Dijkstra y los niveles de prueba** en amenazas a la validez (semana 9).

**Opcionales con buena relación costo/beneficio:** cobertura de las pruebas ocultas y el % de parches que pasan un quality gate.

**No incluir:** CMMI y modelos de madurez, ISO 9001/IEEE 730, ágil (DoR/DoD, Scrum, retrospectivas), DORA, DevSecOps/SBOM, pruebas no funcionales, casos de fallas catastróficas e ISO 25012.

> Nota: `results/results.csv` ya tiene datos, pero el paper todavía dice "RESULTADOS — PENDIENTE".
