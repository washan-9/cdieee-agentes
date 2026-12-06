# CLAUDE.md — Repo `ieee-agentes`

> **Antes de trabajar, lee `ESTADO_Y_TAREAS.md`**: estado actual, decisión pendiente y paquete de trabajo de cada integrante.

## Qué es este repo

Implementación del experimento del paper IEEE (UNMSM, Calidad de Software):
**"Evaluación experimental de cuatro arquitecturas de agentes de IA en el mantenimiento de seis proyectos REST de inventarios"**.

Comparamos 4 arquitecturas de agentes LLM (A1–A4) resolviendo 1 tarea de mantenimiento en cada uno de 6 mini proyectos FastAPI (P1–P6), con 3 repeticiones → 72 trayectorias. Medimos:

| Métrica | Qué | Herramienta |
|---|---|---|
| M1 | % de pruebas ocultas aprobadas | pytest |
| M2 | Complejidad ciclomática media de funciones añadidas/modificadas | radon |
| M3 | % de líneas duplicadas (delta vs. base) | SonarQube |
| M4 | Deuda técnica nueva en minutos (delta `sqale_index` vs. base) | SonarQube |
| Extra | Tiempo (s), tokens in/out, nº de llamadas | logs propios |

## Objetivo AHORA: MVP para el avance

**Mínimo viable, no perfecto.** Prioridad: que corra de punta a punta y produzca `results/results.csv` + tablas + gráficos.

- Primero correr con `--reps 1` (24 trayectorias). Si da tiempo y presupuesto, `--reps 3` (72).
- Si SonarQube da problemas, M3/M4 quedan como `NA` y seguimos. **No bloquear el pipeline por Sonar.**
- Nada de frameworks de agentes (LangChain, LangGraph, CrewAI, AutoGen). Bucle propio con tool calling. Es más simple y más controlable para el experimento.

## Documentos (leer en este orden)

1. `docs/01_CONTRATOS.md`: estructura de carpetas, CLIs y formatos de salida. **Ley del repo.**
2. `docs/02_PLAN.md`: orden de construcción por fases, con checks de "listo".
3. `docs/03_PROYECTOS.md`: especificación de P1–P6 (código base, tarea y pruebas).
4. `docs/04_AGENTES.md`: diseño de A1–A4, herramientas, presupuesto y prompts.
5. `docs/05_EVALUACION.md`: cálculo de M1–M4 y análisis estadístico.
6. `docs/06_PAPER.md`: qué sale del repo hacia el paper (tablas, figuras y capturas).

## Stack

- Python 3.11+, FastAPI, pydantic v2, pytest, httpx (TestClient)
- Cliente LLM: librería `openai` apuntando a un endpoint **compatible con OpenAI** (sirve para Gemini, OpenAI, Groq u OpenRouter cambiando `base_url` y `model` en `config.yaml`)
- radon, pandas, scipy, matplotlib, pyyaml, python-dotenv
- Docker + docker compose (solo para SonarQube)
- Git (cada trayectoria trabaja en una copia temporal con su propio `git init`)

## Reglas para Claude Code

- Seguir los contratos al pie de la letra (nombres de carpetas, flags y columnas del CSV).
- Código simple y legible. Funciones cortas. Sin sobre-ingeniería.
- **Nunca** exponer `hidden_tests/` ni `_reference/` al agente evaluado. El agente trabaja en una copia que no las contiene.
- La API key va en `.env` (`LLM_API_KEY=...`) y **nunca** se commitea. `.env` está en `.gitignore`.
- Todo resultado crudo va a `results/` (diffs, logs y json). No borrar resultados de corridas previas; cada corrida va en su propia carpeta.
- Después de cada fase del plan, correr su check y no avanzar si falla.
- Comentarios y README en español.
