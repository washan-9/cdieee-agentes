# 05 — Evaluación y análisis

## `eval/evaluate.py <run_dir> [--no-sonar]`

Entrada: `results/runs/<run_id>/` con `final/`, `patch.diff` y `run.json`.

### M1 — Corrección funcional
1. Copiar `final/` a un tmp.
2. Copiar `projects/<project>/hidden_tests/` al tmp.
3. `pytest hidden_tests/ -q --junitxml=report.xml` (timeout 120 s).
4. Parsear el XML: `total = tests`, `passed = tests − failures − errors − skipped`.
5. Si pytest no puede ni recolectar (error de import o sintaxis), entonces `passed = 0` y `total = nº de tests` obtenido corriendo la misma suite contra `_reference` (cachear por proyecto). **Las trayectorias fallidas cuentan como 0 %, no se excluyen.**

### M2 — Complejidad ciclomática (radon)
1. Del `patch.diff`, obtener los archivos `.py` modificados (excluir `tests/`) y los rangos de líneas cambiadas (`git diff -U0` → hunks `+start,count`).
2. `radon.complexity.cc_visit(source)` sobre cada archivo de `final/`.
3. Considerar las funciones/métodos cuyo rango `[lineno, endline]` intersecta alguna línea añadida o modificada.
4. `m2_cc_mean` = media de su complejidad; `m2_n_funcs` = cantidad. Si es 0 → NA.

### M3/M4 — SonarQube (opcional, tolerante a fallos)
Setup una vez:
```bash
docker compose up -d                     # sonarqube en :9000 (tarda ~1-2 min)
# login admin/admin → cambiar clave → My Account > Security > generar token → .env SONAR_TOKEN=
```
Para cada análisis, usar el scanner en Docker:
```bash
docker run --rm --network host -v "<dir>:/usr/src" sonarsource/sonar-scanner-cli \
  -Dsonar.projectKey=<key> -Dsonar.sources=app -Dsonar.host.url=http://localhost:9000 -Dsonar.token=$SONAR_TOKEN
```
- **Base:** analizar una vez por proyecto con key `base_<project>` (cachear el resultado en `results/sonar_base.json`).
- **Final:** key = `<run_id>`.
- Esperar a que termine la tarea de cómputo (poll a `/api/ce/component?component=<key>` hasta que no haya tareas en cola), luego:
  `GET /api/measures/component?component=<key>&metricKeys=duplicated_lines_density,duplicated_lines,sqale_index,ncloc`
- `m3_dup_pct_delta = final.duplicated_lines_density − base.duplicated_lines_density`
- `m3_dup_lines_delta = final.duplicated_lines − base.duplicated_lines`
- `m4_debt_min_delta = final.sqale_index − base.sqale_index` (sqale_index ya viene en minutos)
- Cualquier error → NA + warning en consola. **Nunca crashear.**

> Justificación (para el paper): usamos delta contra la base congelada en vez de "new code period" porque cada trayectoria es un análisis aislado; el delta aproxima la deuda introducida por el parche.

### Diff stats
`lines_added` y `lines_removed`: contar líneas `+`/`-` del `patch.diff` (excluyendo las cabeceras `+++`/`---`).

---

## `eval/analyze.py`

1. Cargar `results/results.csv`.
2. **Agregación anti-pseudorreplicación:** por (arch, project) tomar la **mediana** de las repeticiones → tabla de 4 × 6 por métrica.
3. **Tabla de métricas** (`tabla_metricas.md`): una fila por arquitectura y, por columna, M1–M4 como `mediana [min–max]` sobre los 6 proyectos.
4. **Tabla de eficiencia** (`tabla_eficiencia.md`): duración, tokens in, tokens out, llamadas (mediana [min–max]).
5. **Friedman** (`friedman.md`): `scipy.stats.friedmanchisquare` por métrica con los 6 bloques. Reportar χ², p y **W de Kendall** (`W = χ² / (n·(k−1))`, n=6, k=4). Omitir la métrica si hay NA en algún bloque. Nota fija: *"exploratorio, baja potencia (n = 6)"*.
6. **Figuras** (matplotlib, estilo sobrio, fondo blanco, una sola paleta, 300 dpi):
   - `fig_m1_boxplot.png`: M1 por arquitectura (puntos = proyectos)
   - `fig_m2_boxplot.png`: M2 por arquitectura
   - `fig_tokens_bar.png`: tokens totales (in + out) medianos por arquitectura
   - `fig_tiempo_bar.png`: duración mediana por arquitectura
7. Imprimir un resumen corto en la consola (para capturas).
