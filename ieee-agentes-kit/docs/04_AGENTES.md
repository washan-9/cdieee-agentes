# 04 — Agentes A1–A4

## Idea central

Un agente = **bucle de tool calling**. El LLM pide herramientas, el script las ejecuta y le devuelve el resultado, hasta que llama `finish` o se acaba el presupuesto. Las 4 arquitecturas reutilizan el mismo `run_agent_loop` y solo cambian **roles, prompts y encadenamiento**.

Variable controlada: mismo modelo, temperatura, herramientas, pruebas visibles y **presupuesto total de llamadas** (`max_llm_calls_total`, compartido entre roles).

---

## Herramientas (`agents/tools.py`)

Todas reciben rutas **relativas al workdir**. Rechazar rutas absolutas, `..`, y cualquier ruta que contenga `hidden_tests` o `_reference`.

| Tool | Args | Devuelve |
|---|---|---|
| `list_files` | — | lista de archivos del workdir (sin `.git`, `__pycache__`) |
| `read_file` | `path` | contenido (truncar a ~20k caracteres) |
| `write_file` | `path, content` | "ok" (sobrescribe el archivo completo; crea carpetas si faltan) |
| `run_tests` | — | salida de `pytest tests/ -q` (últimos ~4k caracteres) + exit code; timeout 60 s |
| `finish` | `summary` | termina el bucle del rol actual |

El **revisor** solo tiene `list_files`, `read_file`, `run_tests` y `submit_review` (sin `write_file`).
`submit_review(approved: bool, issues: list[str])` termina el rol revisor.

Definir los schemas en formato OpenAI `tools=[{"type":"function","function":{...}}]`.

---

## `run_agent_loop` (`agents/core.py`)

```python
def run_agent_loop(role, system_prompt, messages, tools, budget, logger, phase_cap):
    """
    - budget: objeto compartido con .remaining (llamadas totales que quedan en la trayectoria)
    - phase_cap: máximo de llamadas para ESTE rol en esta fase
    - Repite: llamar LLM → ejecutar tool_calls → anexar resultados
    - Termina si: finish/submit_review, phase_cap alcanzado, budget agotado,
      o el LLM responde sin tool_calls 2 veces seguidas (le recuerda usar tools 1 vez)
    - Loguea cada llamada en log.jsonl
    - Devuelve AgentResult(messages, finished: bool, review: dict|None, calls: int)
    """
```

Manejo de errores: si una tool lanza una excepción, se devuelve el texto del error al LLM (no crashear). Si la API falla tras los reintentos → `status="error"`.

---

## Arquitecturas (`agents/architectures.py`)

Con `B = max_llm_calls_total` (30 por defecto):

### A1 — Agente único directo
```
implementer(cap = B)
```

### A2 — Agente único con autorrevisión
```
implementer(cap = 0.65·B)
→ misma conversación + mensaje SELF_REVIEW (ver prompts)
→ implementer continúa (cap = lo que queda)
```

### A3 — Dos agentes: implementador + revisor
```
implementer(cap = 0.6·B)
→ reviewer(contexto NUEVO: TASK + diff actual; cap = 0.15·B) → submit_review
→ si approved: fin
→ si no: implementer (MISMA conversación del implementador + issues del revisor; cap = lo que queda)
```

### A4 — Tres agentes: implementador + revisor + corrector
```
implementer(cap = 0.5·B)
→ reviewer(contexto NUEVO; cap = 0.15·B) → submit_review
→ si approved: fin
→ si no: corrector(contexto NUEVO: TASK + diff + issues; tools de escritura; cap = lo que queda)
```

> En A3/A4, si el revisor aprueba pronto, sobra presupuesto. Está bien: el presupuesto es un **máximo** igual para todos, no un consumo obligatorio. Se reporta el consumo real en tokens y llamadas.

Para obtener el diff durante la trayectoria: `git diff` en el workdir (helper en `run.py` o en `tools.py`).

---

## Prompts (`agents/prompts.py`)

Escribirlos en español o en inglés, pero **iguales entre arquitecturas** donde el rol es el mismo. Mantenerlos cortos.

**IMPLEMENTER_SYSTEM**
```
Eres un ingeniero de software que mantiene un servicio REST en Python/FastAPI.
Debes resolver la tarea descrita en TASK.md modificando el código del repositorio.
Usa las herramientas para explorar, editar y ejecutar las pruebas visibles.
Reglas: cambios mínimos y limpios; no rompas el comportamiento existente; no agregues dependencias;
no modifiques las pruebas existentes. Cuando termines, llama a finish con un resumen breve.
```
Mensaje inicial del usuario: contenido de `TASK.md` + resultado de `list_files`.

**SELF_REVIEW (A2)**
```
Revisa críticamente tu propio cambio (diff abajo) contra los criterios de TASK.md:
casos borde, códigos HTTP, validaciones, regresiones, duplicación y legibilidad.
Corrige lo necesario y vuelve a llamar a finish.
<diff>
```

**REVIEWER_SYSTEM (A3/A4)**
```
Eres un revisor de código senior. Recibes una tarea y un diff. NO puedes editar archivos.
Verifica que el diff cumpla TODOS los criterios de aceptación, maneje casos borde y códigos HTTP,
no introduzca regresiones ni duplicación innecesaria. Puedes leer archivos y correr las pruebas visibles.
Termina SIEMPRE llamando a submit_review(approved, issues) con issues concretos y accionables.
```

**FEEDBACK_TO_IMPLEMENTER (A3)**
```
Un revisor encontró estos problemas en tu cambio. Corrígelos y llama a finish:
- issue 1 ...
```

**CORRECTOR_SYSTEM (A4)**
```
Eres un ingeniero encargado de corregir un cambio hecho por otro desarrollador,
según las observaciones de un revisor. Aplica correcciones mínimas para resolver cada observación
sin romper lo que ya funciona. Ejecuta las pruebas visibles. Al terminar llama a finish.
```
Mensaje inicial: TASK.md + diff actual + issues del revisor.

---

## Logging

Cada llamada al LLM → una línea en `log.jsonl` (ver contrato). `usage.prompt_tokens` y `usage.completion_tokens` de la respuesta. Si el proveedor no devuelve usage, estimar con `len(text)/4` y marcar `"estimated": true`.

## Reproducibilidad

- `temperature: 0` y el `seed` del proveedor si lo soporta.
- Guardar en `run.json`: el modelo exacto, el `base_url` (sin la key) y un hash de `prompts.py`.
