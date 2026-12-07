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

## 2. Estado actual (6 de diciembre de 2026) — EXPERIMENTO TERMINADO

| Pieza | Estado | Dónde |
|---|---|---|
| Proyectos P1–P6 **v2** (137–187 líneas, 12 pruebas ocultas c/u, duplicación real en P6) | ✅ 6/6 | `projects/`, `docs/03_PROYECTOS.md` |
| Agentes A1–A4 (+ `stop_reason`, `--model`) | ✅ | `agents/` |
| Métricas M1–M4 + M2 Δ vs base + M3/M4 absolutos | ✅ | `eval/`, contrato en `docs/01_CONTRATOS.md` §4 |
| Piloto v1 (24 tray., efecto techo) | ✅ archivado | `results/runs_old/piloto_v1/` |
| Calibración de modelo (5 modelos con A1) | ✅ | ver §3 |
| **Corrida oficial: 72 trayectorias (4 × 6 × 3), DeepSeek, con Sonar** | ✅ 0 fallos, 56 min | `results/results.csv` |
| Tablas y figuras | ✅ | `results/tables/`, `results/figures/` |
| Cobertura de pruebas ocultas (90–98 %) y matriz de trazabilidad | ✅ | `docs/paper/trazabilidad_y_pruebas.md` |
| **Paper completo (borrador)** con Resultados, Discusión, Conclusiones y temas del sílabo | ✅ revisar | `docs/paper/Paper_IEEE_v2_borrador.md` |
| Autores, capturas y armado del .docx | ❌ **pendiente (equipo)** | ver §4 |

## 3. Resultados de la corrida oficial (resumen)

| | A1 | A2 | A3 | A4 |
|---|---|---|---|---|
| M1 (% pruebas ocultas) | 100 | 100 | 100 | 100 |
| M2 (CC media, mediana) | 3,62 | 3,33 | 3,97 | 3,92 |
| M3 Δ en P6 (duplicación) | −29,1 | −29,1 | −29,1 | −29,1 |
| M4 Δ (deuda) | 0 | 0 | 0 | 0 |
| Tokens totales (mediana) | 51k | 301k | 54k | 85k |
| Tiempo (mediana) | 26 s | 131 s | 57 s | 75 s |
| Agotó presupuesto | 2/18 | 10/18 | 4/18 | 5/18 |

- Friedman: **solo costo** es significativo (tokens p = 0,006, W = 0,70; tiempo p = 0,002, W = 0,81). M2 p = 0,57.
- H1 y H2 no se sostienen (efecto techo / todas refactorizan P6); **H3 sí**. La más cara es la **autorrevisión (A2)**, no A4.
- Revisores (A3/A4): solo 18/36 emitieron veredicto dentro de su tope de 5 llamadas; 17 aprobaciones, 1 rechazo.
- Calibración: Qwen4-35B, Solar Mini e Inkling-2-mini también dan 100 %; LFM-2.5 y Bonsai-27B dejan de usar herramientas
  (fallan igual con A1, A3 y A4) → no sirven para comparar arquitecturas. Por eso se mantuvo DeepSeek.
- Quality gate de Sonar **no se reporta**: las 24 trayectorias r1 reutilizaron claves del piloto (artefacto de "código nuevo").
- Costo total del proyecto en OpenRouter: ~US$ 1,03.

---

## 4. Lo que falta (solo equipo)

| # | Tarea | Responsable | Detalle |
|---|---|---|---|
| 1 | **Revisar y fusionar el PR** de esta rama a `main` | ________ | Contiene paquetes A, B, C y D. |
| 2 | **Revisar el paper final** `docs/paper/Paper_IEEE_final.docx` (fuente: `Paper_IEEE_final.md`) | ________ | Ya incluye sílabo (07_COBERTURA_SILABO), 8 tablas, 6 figuras y apéndice con 6 capturas reales. Verificar DOI/páginas de refs [13]–[21]. Si se edita el .md: `python scripts/build_docx.py`. |
| 3 | **Autores y correos** | ________ | Encabezado del paper (placeholders). |
| 4 | **Captura del dashboard de SonarQube** (única que falta) | ________ | Navegador en `localhost:9000` (requiere login). Las demás se regeneran con `python scripts/render_capturas.py`. |
| 5 | **Pulido final en Word** | ________ | Ajustar saltos de tabla/figura si hace falta; el borrador anterior es `Paper_IEEE_v2_borrador.md`. |

Opcional (trabajo futuro, no necesario para entregar): más modelos como factor, revisor con más presupuesto o de otro modelo, repos reales.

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
