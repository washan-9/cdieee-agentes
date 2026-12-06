# Prompt para pegar en Claude Code

> Pon `CLAUDE.md` y la carpeta `docs/` en la raíz de un repo vacío llamado `ieee-agentes`, abre Claude Code ahí y pega esto:

---

Lee `CLAUDE.md` y todos los archivos de `docs/` en orden. Vamos a construir el MVP del experimento.

Ejecuta `docs/02_PLAN.md` fase por fase, de la 0 a la 5:
- Al terminar cada fase, corre su **Check** y muéstrame el resultado en 2–3 líneas.
- Si un check falla, arréglalo antes de seguir.
- No me hagas preguntas salvo que estés bloqueado de verdad. Ante cualquier duda, toma la opción más simple que respete `docs/01_CONTRATOS.md`.
- Haz un commit al final de cada fase con un mensaje claro (`fase 1: proyectos P1-P6`, etc.).

Antes de la Fase 2 detente y pídeme que confirme que ya puse `LLM_API_KEY` en `.env` y el modelo en `config.yaml`.
Antes de la corrida de la Fase 4, estima cuántas llamadas al LLM hará y espera a que te diga "dale".

---

## Prompts de seguimiento útiles

- `Corre python scripts/run_all.py --reps 1 --no-sonar y avísame cuando termine con un resumen de results.csv`
- `Levanta SonarQube con docker compose, guíame para sacar el token y re-evalúa todas las corridas con Sonar`
- `Corre eval.analyze y dame el texto de Resultados preliminares en registro académico formal, listo para pegar en el paper, usando las tablas generadas`
- `Redacta la Discusión siguiendo docs/06_PAPER.md §3 con los resultados reales`
