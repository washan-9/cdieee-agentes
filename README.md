# ieee-agentes

Experimento del paper IEEE (UNMSM, Calidad de Software): evaluación de cuatro arquitecturas
de agentes de IA (A1–A4) en el mantenimiento de seis proyectos REST de inventarios (P1–P6).

Ver `CLAUDE.md` y `docs/` para el diseño completo.

## Instalación

```bash
uv venv .venv                         # o: python3 -m venv .venv
source .venv/bin/activate
uv pip install -r requirements.txt    # o: pip install -r requirements.txt
cp .env.example .env        # poner LLM_API_KEY (y SONAR_TOKEN si se usa Sonar)
```

Ajustar `base_url` y `model` en `config.yaml` según el proveedor del LLM.

## Uso

```bash
python scripts/check_projects.py                                  # valida P1–P6
python -m agents.run --arch A1 --project P1_catalogo --rep 1      # una trayectoria
python -m eval.evaluate results/runs/A1_P1_catalogo_r1 --no-sonar # evalúa una trayectoria
python scripts/run_all.py --reps 3 --workers 3                    # corrida completa (paralela)
python scripts/sonar_quality_gates.py                             # quality gate por trayectoria
python -m eval.analyze                                            # tablas y figuras
python -m agents.run --arch A1 --project P1_catalogo --rep 0 --model <id>   # probar otro modelo
```

## SonarQube (opcional)

```bash
docker compose up -d   # http://localhost:9000, login admin/admin
```
Generar un token en My Account > Security y ponerlo en `.env` como `SONAR_TOKEN`.
Si Sonar no está disponible, M3/M4 quedan como `NA`.
