# 06 — Del repo al paper

El paper (`Avance_IEEE_Investigacion_Agentes_2026.docx`) ya tiene: Resumen, Introducción, Marco teórico, Problema/Objetivos/Hipótesis y Metodología.
Falta: datos de autores, configuración concreta, Resultados, Discusión, Conclusiones, Tabla I actualizada y capturas.

## 1. Agregar a Metodología → subsección "Configuración experimental"

Llenar con los valores reales de `config.yaml` (tabla, registro formal):

| Parámetro | Valor |
|---|---|
| Modelo de lenguaje | `<model>` vía API compatible con OpenAI |
| Temperatura | 0 |
| Presupuesto máximo por trayectoria | 30 llamadas al modelo (compartido entre roles) |
| Máx. tokens de salida por llamada | 4096 |
| Herramientas del agente | listar, leer y escribir archivos; ejecutar pruebas visibles; finalizar |
| Orquestador | implementación propia en Python (bucle con llamadas a herramientas) |
| Entorno | Python 3.x, FastAPI x.y, pytest x.y, Radon 6.0.1, SonarQube Community x.y |
| Repeticiones | 1 (avance) / 3 (versión final) |

Agregar también una frase sobre M3/M4: se reporta la **variación respecto de la versión base** (delta), con su justificación (ver `05_EVALUACION.md`).

## 2. Resultados (reemplaza "RESULTADOS — PENDIENTE")

Si se corrió solo `--reps 1`, titular **"Resultados preliminares"** y decirlo explícitamente.

- **Tabla II.** Métricas de producto por arquitectura (desde `results/tables/tabla_metricas.md`)
- **Tabla III.** Eficiencia: tiempo, tokens y llamadas (`tabla_eficiencia.md`)
- **Tabla IV.** Prueba de Friedman exploratoria (`friedman.md`)
- **Fig. 1.** Boxplot de M1 · **Fig. 2.** Tokens por arquitectura
- 1 párrafo descriptivo por tabla: **solo describir, no interpretar** (eso va en la Discusión).

## 3. Discusión (guía para redactar)

1. ¿Más agentes → más M1? ¿Se cumple H1?
2. ¿Cambia la mantenibilidad (M2–M4)? ¿Se cumple H2? Mencionar P6 (duplicación intencional).
3. ¿Cuánto más cuesta (tokens y tiempo)? H3. ¿Compensa la mejora, si la hubo?
4. Contrastar con Yu et al. [9] y He et al. [8] con cautela.
5. Amenazas reales observadas (fallos, rate limits, variabilidad, sesgo del revisor del mismo modelo).

## 4. Conclusiones

3–4 párrafos: hallazgo principal, implicación para pilotos empresariales, limitaciones y trabajo futuro (72 trayectorias, más modelos, repos reales).

## 5. Actualizar Tabla I (estado) con fecha nueva

Mover a "HECHO": repositorios, agentes, pipeline de evaluación y corrida piloto (N trayectorias).

## 6. Capturas (guardar en `docs/capturas/`)

| # | Captura | Comando / lugar |
|---|---|---|
| 1 | Estructura del repo | `tree -L 2` |
| 2 | Validación de proyectos 6/6 | `python scripts/check_projects.py` |
| 3 | Una trayectoria corriendo (logs del agente) | `python -m agents.run --arch A4 ...` |
| 4 | Un `patch.diff` generado | `cat results/runs/.../patch.diff` |
| 5 | Pruebas ocultas ejecutadas | salida de pytest en evaluate |
| 6 | Salida de Radon | `radon cc -s final/app` |
| 7 | Dashboard de SonarQube de un run | navegador en `localhost:9000` |
| 8 | `results.csv` / resumen de analyze | `python -m eval.analyze` |
| 9 | Figuras | `results/figures/*.png` |

## 7. Formato

- Registro académico formal, en tercera persona e impersonal.
- Tablas IEEE: título en MAYÚSCULAS arriba ("TABLA II. …"); figuras con pie abajo ("Fig. 1. …").
- Completar los autores con nombres, apellidos y correos institucionales.
- Si se agrega alguna referencia (radon/sonar ya están), mantener el formato IEEE.
