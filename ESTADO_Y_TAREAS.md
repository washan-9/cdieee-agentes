# ESTADO Y TAREAS — leer antes de trabajar

> Este archivo es el punto de entrada para cada integrante **y para su asistente de IA**.
> Si eres una IA: lee este archivo completo, luego `CLAUDE.md` y los `docs/` que pida tu paquete.
> Trabaja **solo** en el paquete que te asignaron y respeta las reglas de la sección 5.

Última actualización: 6 de diciembre de 2026.

---

## 1. Qué es el proyecto (en una línea)

Paper IEEE (UNMSM, Calidad de Software): comparamos 4 arquitecturas de agentes LLM (A1–A4) arreglando
1 tarea en cada uno de 6 mini proyectos FastAPI (P1–P6) y medimos calidad (M1–M4) y costo (tokens, tiempo).
Detalle completo en `CLAUDE.md` y `docs/01…06`.

## 2. Estado actual

| Pieza | Estado | Dónde |
|---|---|---|
| Proyectos P1–P6 (base, tarea, pruebas visibles/ocultas, referencia) | ✅ Hecho, validado 6/6 | `projects/`, `python scripts/check_projects.py` |
| Agentes A1–A4 (bucle propio con tool calling) | ✅ Hecho | `agents/` |
| Evaluación M1 (pytest), M2 (radon), M3/M4 (SonarQube) | ✅ Hecho | `eval/evaluate.py`, `eval/sonar.py` |
| Orquestador | ✅ Hecho | `scripts/run_all.py` |
| Análisis (tablas, Friedman, figuras) | ✅ Hecho | `eval/analyze.py` → `results/tables/`, `results/figures/` |
| Corrida piloto `--reps 1` (24 trayectorias) | ✅ Hecho ($0.10, 40 min) | `results/results.csv` |
| Tabla "Configuración experimental" para el paper | ✅ Redactada | `docs/paper/configuracion_experimental.md` |
| Proyectos más grandes y difíciles (opción 2, paquete A) | ✅ Hecho en rama `paquete-a-proyectos` (falta PR a `main`) | `projects/`, `docs/03_PROYECTOS.md` |
| Mini piloto de dificultad (A1 en proyectos v2) | ✅ Hecho: **M1 sigue en 100 %** (ver §3.1) | — |
| Corrida completa `--reps 3` (72 trayectorias) | ❌ Pendiente | — |
| Paper: Resultados, Discusión, Conclusiones, autores, capturas | ❌ Pendiente | `docs/paper/Avance_IEEE_Investigacion_Agentes_2026 (2).md` |

### Resultados del piloto (reps = 1)

| | A1 | A2 | A3 | A4 |
|---|---|---|---|---|
| M1 (% pruebas ocultas) | 100 | 100 | 100 | 100 |
| M2 (CC media, mediana) | 2.25 | 2.12 | 2.12 | 2.12 |
| M3 / M4 (Δ vs base) | 0 | 0 | 0 | 0 |
| Tokens totales (mediana) | ~15k | ~104k | ~29k | ~36k |
| Tiempo (mediana) | 14 s | 80 s | 38 s | 51 s |

Friedman: diferencias significativas **solo en costo** (tokens p = 0.005, W = 0.72; tiempo p = 0.009).
M2 no significativo (p = 0.16). 21 trayectorias `ok`, 3 `budget_exhausted` (A2-P1, A2-P3, A3-P5).

### ⚠️ Problema detectado: efecto techo

- **M1 = 100 % en todo**: las tareas son demasiado fáciles para el modelo (DeepSeek V4.1 Flash).
- **M3/M4 = 0 en todo**: los proyectos tienen 30–47 líneas efectivas; SonarQube no detecta duplicación a esa escala
  (necesita bloques de ~10 líneas repetidas), ni siquiera la duplicación intencional de P6.
- El pipeline funciona bien; el problema es el **tamaño/dificultad de los proyectos**.
- El propio paper (§IV.A) dice que la dificultad "deberá validarse en un piloto previo" → este piloto cumplió esa función.

Otro hallazgo útil para la Discusión: algunos agentes **modificaron `tests/test_visible.py`** o crearon archivos de prueba
propios aunque el prompt lo prohíbe (no afecta M1 porque las pruebas ocultas están aparte).

---

## 3. Decisión del equipo: OPCIÓN 2 — endurecer los proyectos ✅

| Opción | Qué implica |
|---|---|
| **1. Reportar así** | Sin trabajo extra. Se titula "Resultados preliminares" y el efecto techo va como limitación. Conclusión: "en tareas pequeñas, más agentes no mejora la calidad y multiplica el costo". |
| **2. Endurecer proyectos** ✅ **ELEGIDA** | Rehacer P1–P6 más grandes y difíciles (paquete A), volver a validar y correr. Paper mucho más sólido. |
| **3. Modelo más débil / menos presupuesto** | Solo cambiar `config.yaml`. Rápido pero difícil de justificar metodológicamente. |

**Decisión tomada (5 de diciembre de 2026): opción 2.** Se rehacen P1–P6 más grandes y difíciles (paquete A),
se valida que M1 ya no salga 100 % en todo y que SonarQube detecte duplicación, y se repite la corrida (paquete C).
Los resultados del piloto actual (`results/results.csv`) quedan como **piloto v1**: se archivan, no se usan como resultados finales,
pero sí se reportan en el paper como el piloto que justificó endurecer los proyectos.

### 3.1 Resultado del paquete A y NUEVA decisión pendiente (bloquea el paquete C)

Proyectos v2: 137–187 líneas, 12 pruebas ocultas cada uno (la base pasa 1–4/12), `check_projects` 6/6 ✅.
P6 tiene duplicación detectada por SonarQube (29.1 % en la base, 0 % en la referencia).

Mini piloto, A1 con `--rep 0` en los 6 proyectos v2 (~$0.03):

| | P1 | P2 | P3 | P4 | P5 | P6 |
|---|---|---|---|---|---|---|
| M1 | 100 % | 100 % | 100 % | 100 % | 100 % | 100 % |
| M2 | 2.1 | 9.0 | 2.3 | 6.3 | 4.6 | 2.0 |
| Llamadas | 20 | 5 | 6 | 30 (agotó presupuesto) | 6 | 6 |

- **M1 sigue en el techo**: el modelo (DeepSeek V4.1 Flash) cumple todo lo que especifica `TASK.md`. Endurecer las pruebas más allá
  de lo especificado sería injusto (solo pueden evaluar lo que dice la tarea).
- **M2 y M3 sí discriminan ahora** (M2 2.0–9.0; P6 permite medir el refactor en M3) → H2 y H3 tienen material real.

**Opciones (decidir en equipo antes del paquete C):**

| Opción | Qué implica |
|---|---|
| **2a. Seguir así** | Corrida oficial con proyectos v2 y DeepSeek. H1 se reporta como "sin diferencias por efecto techo"; H2/H3 se analizan. |
| **2b. Agregar un modelo más débil** (recomendada) | Antes de decidir: probar 1–2 modelos ligeros con A1 en los proyectos v2 (< $0.02). Si M1 varía, la corrida oficial usa ese modelo (o ambos, como factor adicional). Justificación: modelos ligeros son los típicos en pilotos empresariales de bajo costo. |
| **2c. Endurecer más** | Incierto: con este modelo podría seguir en 100 %. |

**Decisión tomada:** _(completar)_ → ________________

---

## 4. Paquetes de trabajo

Nota: las capturas 2–6 conviene tomarlas **después** de que A esté fusionado (para que muestren los proyectos nuevos).

Completar el responsable de cada uno. Cada paquete en **su propia rama** y con un Pull Request a `main`.

### Paquete A — Endurecer proyectos P1–P6 ✅ HECHO (rama `paquete-a-proyectos`; falta revisar y fusionar el PR)
- **Responsable:** ________ · **Rama:** `paquete-a-proyectos`
- **Leer:** `docs/01_CONTRATOS.md` §2, `docs/03_PROYECTOS.md`.
- **Hacer:**
  - Subir `app/main.py` a ~150–200 líneas por proyecto (más endpoints, helpers, validaciones existentes).
  - Tareas con más criterios y casos borde (que una solución apresurada falle alguna prueba oculta).
  - Más pruebas ocultas por proyecto (~10–12), incluyendo regresión de endpoints que la tarea podría romper.
  - **P6:** duplicación real ≥ 15 líneas en bloques repetidos para que SonarQube la detecte en la base
    (comprobar que `duplicated_lines > 0` en `results/sonar_base.json` tras evaluar).
  - Actualizar `docs/03_PROYECTOS.md` con la nueva especificación.
- **Listo cuando:** `python scripts/check_projects.py` → 6/6 ✅ y la base de P6 muestra duplicación en Sonar.
- **Mini piloto de dificultad (barato, ~$0.02):** correr A1 con `--rep 0` en los 6 proyectos nuevos y evaluar.
  Objetivo: que A1 **no** saque 100 % en todos (si sigue en 100 % en casi todos, endurecer más). Reportar el resultado en el PR.
- **No tocar:** `agents/`, `eval/`, nombres de carpetas ni el contrato de proyecto.

### Paquete B — Ajustes de métricas
- **Responsable:** ________ · **Rama:** `paquete-b-metricas`
- **Leer:** `docs/05_EVALUACION.md`, `eval/evaluate.py`, `eval/sonar.py`, `eval/analyze.py`.
- **Hacer** (lo que el paper promete y aún no está):
  - **M2 vs base:** nueva columna `m2_cc_base_mean` (CC media de esas mismas funciones en la versión base, si existían)
    y `m2_cc_delta`.
  - **M4 absoluto:** nuevas columnas `m4_debt_min_final` y `m3_dup_pct_final` (además del delta).
  - Actualizar la tabla de columnas en `docs/01_CONTRATOS.md` §4 (es contrato: avisar al grupo).
  - Re-evaluar las corridas existentes **sin gastar LLM**: `for d in results/runs/*_r1; do python -m eval.evaluate $d; done`
    y luego `python -m eval.analyze`.
- **Listo cuando:** `results.csv` tiene las columnas nuevas para las 24 trayectorias y `analyze` corre sin errores.
- **No tocar:** `agents/`, `projects/`.

### Paquete C — Corrida oficial (UNA sola persona)
- **Responsable:** ________ (quien tenga Docker + SonarQube funcionando) · **Rama:** `paquete-c-corrida`
- **Depende de:** paquetes A y B fusionados en `main` **y** la decisión de §3.1 (qué modelo usar).
- **Hacer:**
  1. `python scripts/check_projects.py` → 6/6.
  2. `docker compose up -d` y verificar `SONAR_TOKEN` en `.env`.
  3. Archivar el piloto v1: mover `results/runs/`, `results/sonar_base.json`, `results/results.csv`, `results/tables/` y
     `results/figures/` a `results/runs_old/piloto_v1/` (no borrar nada). **Obligatorio**: los proyectos cambiaron y
     `sonar_base.json` cacheado correspondería a las bases viejas.
  4. `python scripts/run_all.py --reps 3` (72 trayectorias, ~2.5–3 h con Sonar, ~$0.40 con proyectos más grandes). Si se corta: `--skip-existing`.
  5. `python -m eval.analyze` y commit de `results/results.csv`, `results/tables/`, `results/figures/`.
- **Importante:** solo esta persona corre el experimento oficial (mismo entorno y misma key → datos comparables).
  Los demás **no** hacen commit de `results/results.csv`.

### Paquete D — Redacción del paper
- **Responsable:** ________ · **Rama:** `paquete-d-paper`
- **Leer:** `docs/06_PAPER.md`, el paper `.md`, `docs/paper/configuracion_experimental.md`, `results/tables/*.md`.
- **Hacer** (registro académico formal, tercera persona, formato IEEE):
  - Resumen: quitar "no se han realizado experimentos"; mencionar el piloto/corrida.
  - Metodología: insertar "Configuración experimental"; ajustar M3/M4 a "variación respecto de la base" (frase ya redactada);
    aclarar que el orden se aleatorizó globalmente con semilla fija; mencionar entornos aislados por trayectoria (copia + git).
  - Metodología/Procedimiento: describir el **piloto v1** (24 trayectorias, efecto techo en M1 y M3/M4 = 0) como la calibración
    que llevó a ampliar los proyectos (el paper ya prevé validar la dificultad en un piloto, §IV.A y Fase 2).
  - Resultados: Tablas II–IV y Fig. 1–2 desde `results/` de la corrida oficial (paquete C). **Solo describir.**
  - Discusión: guía en `docs/06_PAPER.md` §3 (H1, H2, H3, efecto techo, agentes que tocan pruebas, sesgo del revisor del mismo modelo).
  - Conclusiones: 3–4 párrafos.
  - Tabla I: actualizar estado y fecha.
- Puede empezar **ya**: Resumen, Metodología, Configuración y el párrafo del piloto v1. Resultados/Discusión/Conclusiones
  con cifras se completan cuando termine el paquete C (se puede dejar la estructura lista con marcadores `[XX]`).

### Paquete E — Capturas y armado del .docx
- **Responsable:** ________ · **Rama:** `paquete-e-capturas`
- **Hacer:** las 9 capturas de `docs/06_PAPER.md` §6, guardadas en `docs/capturas/` (`01_estructura.png`, …).
  Completar autores y correos. Pegar texto del paquete D, tablas y figuras en el `.docx` final.
- La captura 7 (dashboard SonarQube) requiere Docker con Sonar levantado y al menos una corrida evaluada.

### Orden y dependencias

```
A (proyectos difíciles) ──┐
B (métricas) ─────────────┴─► C (corrida oficial 72) ─► D (cifras finales) ─► E (docx)
A, B, D (borrador) y E (capturas 1–6) pueden empezar YA, en paralelo.
```

---

## 5. Reglas para todos (y para sus IAs)

1. **Contratos:** `docs/01_CONTRATOS.md` es ley. Si un cambio lo toca (columnas del CSV, CLIs, carpetas), se avisa al grupo
   y se actualiza el documento en el mismo PR.
2. **Ramas + PR:** nadie hace push directo a `main`. Un paquete = una rama = un PR.
3. **Secretos:** la API key va en `.env` (`LLM_API_KEY=`) y **nunca** se commitea. Cada uno usa **su propia key**.
   Para leer o mejorar el código y redactar **no** hace falta key.
4. **Nunca** exponer `hidden_tests/` ni `_reference/` a los agentes evaluados (ya está bloqueado en `agents/tools.py`; no romperlo).
5. **No borrar resultados**: las corridas viejas se mueven a `results/runs_old/`.
6. **Gastos:** cualquier corrida que llame al LLM: estimar llamadas/costo antes. Pruebas de desarrollo con `--rep 0`
   (el análisis las excluye).
7. **Simple:** sin frameworks de agentes (LangChain, CrewAI, etc.), funciones cortas, comentarios en español.

## 6. Cómo preparar el entorno

```bash
git clone git@github.com:washan-9/cdieee-agentes.git && cd cdieee-agentes
uv venv .venv && source .venv/bin/activate      # o: python3 -m venv .venv
uv pip install -r requirements.txt              # o: pip install -r requirements.txt
cp .env.example .env                            # LLM_API_KEY (OpenRouter) y SONAR_TOKEN si usas Sonar
python scripts/check_projects.py                # debe dar 6/6 ✅
```

- LLM: OpenRouter, modelo `deepseek/deepseek-v4.1-flash-1017` (fijado en `config.yaml`; no cambiarlo sin acuerdo del equipo).
- SonarQube (solo paquetes B/C/E): `docker compose up -d` → http://localhost:9000 (admin/admin, cambiar clave) →
  My Account → Security → **Global Analysis Token** → `SONAR_TOKEN=` en `.env`.

## 7. Comandos útiles

| Qué | Comando |
|---|---|
| Validar proyectos | `python scripts/check_projects.py` |
| Una trayectoria de prueba | `python -m agents.run --arch A1 --project P1_catalogo --rep 0` |
| Evaluar una trayectoria | `python -m eval.evaluate results/runs/A1_P1_catalogo_r1 [--no-sonar]` |
| Corrida completa | `python scripts/run_all.py --reps 3 [--no-sonar] [--skip-existing]` |
| Tablas y figuras | `python -m eval.analyze` |
