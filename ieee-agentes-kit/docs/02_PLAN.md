# 02 — Plan de construcción (MVP)

Ejecutar fase por fase. Cada fase tiene un **Check** y no se avanza hasta que pase.

---

## Fase 0 — Esqueleto (≈20 min)

- Crear la estructura de `01_CONTRATOS.md §1` (carpetas vacías con `__init__.py` donde haga falta).
- `requirements.txt`: `fastapi httpx pytest openai pyyaml python-dotenv radon pandas scipy matplotlib requests`
- `.gitignore`, `.env.example`, `config.yaml` (§6), `README.md` corto (cómo instalar y correr).
- `docker-compose.yml` con `sonarqube:community` en el puerto 9000 (volúmenes para data/extensions/logs).

**Check:** `pip install -r requirements.txt` sin errores; `python -c "import fastapi, openai, radon"` ok.

---

## Fase 1 — Proyectos P1–P6 (≈1–2 h)

- Crear `projects/_template/` siguiendo `01_CONTRATOS.md §2`.
- Crear P1–P6 según `docs/03_PROYECTOS.md`: app base, `tests/`, `hidden_tests/`, `_reference/main.py` y `TASK.md`.
- Crear `scripts/check_projects.py` que, para cada proyecto:
  1. corre `pytest tests/` en la base → debe pasar
  2. corre `pytest hidden_tests/` en la base → debe tener **al menos 1 fallo**
  3. copia a un tmp, reemplaza `app/main.py` por `_reference/main.py`, corre `tests/` + `hidden_tests/` → deben pasar **todas**
  4. imprime una tabla ✅/❌

**Check:** `python scripts/check_projects.py` → 6/6 ✅.

---

## Fase 2 — Agentes (≈1–2 h)

Seguir `docs/04_AGENTES.md`.
1. `agents/llm.py`: wrapper `chat(messages, tools) -> (message, usage)` con reintentos y backoff.
2. `agents/tools.py`: `list_files`, `read_file`, `write_file`, `run_tests`, `finish`, todo confinado al workdir (rechazar `..`, rutas absolutas, `hidden_tests`, `_reference`).
3. `agents/core.py`: `run_agent_loop(role, system_prompt, messages, tools, budget, logger) -> AgentResult`.
4. `agents/architectures.py`: A1–A4.
5. `agents/run.py`: CLI del contrato §3.

**Check rápido (barato):** `python -m agents.run --arch A1 --project P1_catalogo --rep 0` genera `results/runs/A1_P1_catalogo_r0/` con `patch.diff` no vacío, `run.json` y `log.jsonl`. Luego lo mismo con A4.

---

## Fase 3 — Evaluación (≈1 h)

Seguir `docs/05_EVALUACION.md`.
1. `eval/evaluate.py` con M1, M2 y diff stats (sin Sonar primero, flag `--no-sonar`).
2. `eval/sonar.py` + integración. Si Sonar no responde → NA + warning, nunca crash.

**Check:** `python -m eval.evaluate results/runs/A1_P1_catalogo_r0 --no-sonar` agrega una fila coherente a `results/results.csv`. Después probar con Sonar levantado.

---

## Fase 4 — Orquestación y corrida (≈30 min de setup; la corrida va sola)

`scripts/run_all.py`:
- Flags: `--reps N` (default de config), `--projects`, `--archs`, `--no-sonar`, `--skip-existing`.
- Genera todas las combinaciones (arch × project × rep) y las **baraja con la seed** (aleatorización del orden, como dice la metodología).
- Para cada una: `agents.run` y después `eval.evaluate`. Si una falla, se registra y se sigue.
- `--skip-existing`: no repetir run_ids que ya tienen `run.json` (para reanudar si se corta).
- Barra de progreso simple con print.

**Corrida MVP:** `python scripts/run_all.py --reps 1` → 24 trayectorias.
**Corrida completa (si hay tiempo):** `python scripts/run_all.py --reps 3 --skip-existing` → 72.

**Check:** `results/results.csv` con 24 (o 72) filas.

---

## Fase 5 — Análisis (≈30 min)

`eval/analyze.py` según `05_EVALUACION.md §Análisis`.

**Check:** existen las tablas y figuras de `01_CONTRATOS.md §5`.

---

## Fase 6 — Material para el paper (≈30 min)

Seguir `docs/06_PAPER.md`: capturas y pegar las tablas en el docx.

---

## Si algo se complica (recortes permitidos, en este orden)

1. SonarQube no levanta → `--no-sonar`; M3/M4 = NA; se reporta como limitación.
2. Rate limit de la capa gratuita → bajar `max_llm_calls_total` a 20 para TODAS las arquitecturas, o cambiar a un modelo de pago barato.
3. Poco tiempo → 3 proyectos (P1, P3, P5) × 4 arch × 1 rep = 12 trayectorias, reportado como "piloto".
