# 01 — Contratos (no cambiar sin avisar al grupo)

## 1. Estructura del repo

```
ieee-agentes/
├── CLAUDE.md
├── README.md
├── config.yaml
├── .env.example            ← LLM_API_KEY=  SONAR_TOKEN=
├── .gitignore              ← .env, results/, __pycache__/, .venv/, workdirs/
├── requirements.txt
├── docker-compose.yml      ← SonarQube community
├── projects/
│   ├── _template/
│   ├── P1_catalogo/
│   ├── P2_existencias/
│   ├── P3_movimientos/
│   ├── P4_reservas/
│   ├── P5_auditoria/
│   └── P6_reposicion/
├── agents/
│   ├── llm.py              ← cliente LLM + conteo de tokens
│   ├── tools.py            ← herramientas del agente (sandbox en workdir)
│   ├── core.py             ← bucle agente genérico (run_agent_loop)
│   ├── architectures.py    ← A1, A2, A3, A4
│   ├── prompts.py          ← todos los prompts en un solo lugar
│   └── run.py              ← CLI de una trayectoria
├── eval/
│   ├── evaluate.py         ← CLI: evalúa una trayectoria → fila CSV
│   ├── sonar.py            ← helper SonarQube (opcional, tolerante a fallos)
│   └── analyze.py          ← results.csv → tablas + figuras
├── scripts/
│   ├── run_all.py          ← orquesta las N trayectorias en orden aleatorio
│   └── check_projects.py   ← valida P1–P6 (base falla hidden, referencia pasa)
└── results/                ← generado, en .gitignore salvo results.csv y tables/figures
```

## 2. Contrato de proyecto (`projects/Px_nombre/`)

```
Px_nombre/
├── app/
│   ├── __init__.py
│   └── main.py             ← FastAPI, almacenamiento EN MEMORIA (dict/list), sin BD
├── tests/                  ← pruebas VISIBLES (el agente las ve y las puede correr)
│   └── test_visible.py
├── hidden_tests/           ← pruebas OCULTAS de aceptación (el agente NUNCA las ve)
│   └── test_hidden.py
├── _reference/             ← solución de referencia (el agente NUNCA la ve)
│   └── main.py             ← versión de app/main.py que resuelve la tarea
├── conftest.py             ← fixture `client` que resetea el estado en memoria
├── TASK.md                 ← tarea de mantenimiento (historia de usuario + criterios)
└── requirements.txt        ← fastapi, httpx, pytest
```

Reglas:
- `app/` debe exponer `app = FastAPI()` y una función `reset_state()` que limpia los datos en memoria (la usa `conftest.py`).
- Tamaño: 80–200 líneas en `app/main.py`. Pequeño a propósito.
- `pytest tests/` **pasa** en la versión base.
- `pytest hidden_tests/` **falla** en la versión base (al menos parcialmente) y **pasa al 100 %** si se reemplaza `app/main.py` por `_reference/main.py`.
- `hidden_tests/` incluye pruebas de la tarea **y** de regresión (que lo viejo siga funcionando).
- `TASK.md` no menciona nombres de pruebas ocultas; solo describe el comportamiento esperado.

## 3. Contrato de ejecución de agente

```bash
python -m agents.run --arch A1 --project P1_catalogo --rep 1 [--seed 42]
```

Comportamiento:
1. Copia `projects/P1_catalogo/` a `workdirs/A1_P1_catalogo_r1/` **excluyendo** `hidden_tests/` y `_reference/`.
2. `git init` + commit "base" en el workdir.
3. Ejecuta la arquitectura. El agente solo puede tocar archivos dentro del workdir.
4. Al terminar: `git diff base` → `patch.diff`.

Salida en `results/runs/A1_P1_catalogo_r1/`:

| Archivo | Contenido |
|---|---|
| `patch.diff` | diff final contra la base |
| `log.jsonl` | una línea por llamada al LLM: `{ts, role, call_idx, input_tokens, output_tokens, tool_calls:[{name,args_summary}], finish_reason}` |
| `run.json` | resumen (ver abajo) |
| `final/` | copia del workdir final (sin `.git`) para evaluar |

`run.json`:
```json
{
  "run_id": "A1_P1_catalogo_r1",
  "arch": "A1", "project": "P1_catalogo", "rep": 1,
  "model": "…", "temperature": 0,
  "status": "ok | budget_exhausted | error | timeout",
  "error": null,
  "duration_s": 0.0,
  "llm_calls": 0,
  "input_tokens": 0, "output_tokens": 0,
  "calls_by_role": {"implementer": 0, "reviewer": 0, "corrector": 0},
  "started_at": "ISO", "finished_at": "ISO"
}
```

## 4. Contrato de evaluación

```bash
python -m eval.evaluate results/runs/A1_P1_catalogo_r1 [--no-sonar]
```

Agrega (o reemplaza si ya existe ese `run_id`) una fila en `results/results.csv`:

| Columna | Tipo | Nota |
|---|---|---|
| run_id, arch, project, rep | str/int | de run.json |
| status | str | de run.json |
| m1_pass_pct | float | 100 × passed / total de hidden_tests |
| hidden_passed, hidden_total | int | |
| m2_cc_mean | float / NA | CC media de funciones añadidas o modificadas |
| m2_n_funcs | int | nº de funciones consideradas |
| m2_cc_delta_total | int / NA | CC total de los archivos fuente modificados: final − base |
| m3_dup_pct_delta | float / NA | dup% final − dup% base |
| m3_dup_lines_delta | int / NA | |
| m4_debt_min_delta | float / NA | sqale_index final − base (min) |
| m3_dup_pct_final | float / NA | dup% del código final (valor absoluto) |
| m4_debt_min_final | float / NA | sqale_index del código final en min (valor absoluto) |
| lines_added, lines_removed | int | del diff |
| duration_s, llm_calls, input_tokens, output_tokens | num | de run.json |

## 5. Contrato de análisis

```bash
python -m eval.analyze
```
Lee `results/results.csv` y produce:
- `results/tables/tabla_metricas.md` y `.csv`
- `results/tables/tabla_eficiencia.md` y `.csv`
- `results/tables/friedman.md`
- `results/figures/fig_m1_boxplot.png`, `fig_m2_boxplot.png`, `fig_tokens_bar.png`, `fig_tiempo_bar.png`

## 6. `config.yaml`

```yaml
llm:
  base_url: "https://generativelanguage.googleapis.com/v1beta/openai/"  # o el de OpenAI/Groq/OpenRouter
  model: "gemini-2.5-flash"         # verificar el nombre vigente del modelo
  api_key_env: "LLM_API_KEY"
  temperature: 0
  max_output_tokens: 4096
  request_timeout_s: 120
  retry: {max_retries: 5, backoff_s: 10}   # para límites de la capa gratuita

budget:
  max_llm_calls_total: 30   # IGUAL para A1–A4 (presupuesto compartido)
  run_timeout_s: 900

experiment:
  projects: [P1_catalogo, P2_existencias, P3_movimientos, P4_reservas, P5_auditoria, P6_reposicion]
  archs: [A1, A2, A3, A4]
  reps: 3
  seed: 2026

sonar:
  enabled: true
  host: "http://localhost:9000"
  token_env: "SONAR_TOKEN"
```
