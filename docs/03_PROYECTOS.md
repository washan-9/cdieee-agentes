# 03 — Proyectos P1–P6

Todos: FastAPI con almacenamiento en memoria, `reset_state()`, IDs autoincrementales, pydantic v2.
Cada tarea debe resolverse con un cambio de **10–60 líneas**. Ni triviales ni enormes.

Formato de `TASK.md` (igual en todos):

```markdown
# Tarea de mantenimiento — <Px>
**Tipo:** correctivo | perfectivo
**Historia de usuario:** Como <rol>, quiero <x>, para <y>.
## Criterios de aceptación
1. ...
## Restricciones
- No cambiar el comportamiento de los endpoints existentes salvo lo indicado.
- No agregar dependencias nuevas.
```

---

## P1 — Catálogo de productos (`P1_catalogo`) — CORRECTIVO

**Base:** CRUD de productos `{id, sku, name, price, category}`.
`POST /products`, `GET /products`, `GET /products/{id}`, `PUT /products/{id}`, `DELETE /products/{id}`.
**Bug intencional:** se permite crear o actualizar productos con SKU duplicado y con `price <= 0`.

**Tarea:**
1. El SKU es único sin distinguir mayúsculas y minúsculas (`ab-1` == `AB-1`). Duplicado en POST o PUT → **409**.
2. `price` debe ser > 0 → **422**.
3. El SKU se guarda normalizado en mayúsculas.

**Pruebas ocultas (≈7):** duplicado exacto → 409; duplicado con otras mayúsculas → 409; PUT a un SKU de otro → 409; PUT con su mismo SKU → 200; price 0 → 422; price negativo → 422; SKU guardado en mayúsculas; regresión de CRUD básico.

---

## P2 — Existencias por almacén (`P2_existencias`) — PERFECTIVO

**Base:** `{product_id, warehouse, quantity}`. `PUT /stock/{product_id}/{warehouse}` (set quantity), `GET /stock/{product_id}` (lista por almacén), `GET /stock` (todo).

**Tarea:** nuevo endpoint `GET /stock/low?threshold=N`:
1. Devuelve los productos cuya cantidad **total** (suma de almacenes) sea **< threshold**.
2. Formato: `[{"product_id": int, "total": int}]` ordenado por `total` ascendente y luego por `product_id`.
3. `threshold` por defecto = 10; si es negativo → 422.

**Pruebas ocultas (≈6):** suma entre almacenes; orden; desempate por id; default 10; threshold negativo 422; lista vacía si ninguno está bajo; regresión.

---

## P3 — Movimientos de inventario (`P3_movimientos`) — CORRECTIVO

**Base:** `POST /movements` `{product_id, type: "IN"|"OUT", quantity}` que actualiza el saldo; `GET /movements`, `GET /balance/{product_id}`.
**Bug intencional:** un `OUT` mayor que el saldo deja saldo negativo, y `quantity` acepta 0 o negativos.

**Tarea:**
1. Un `OUT` que deje saldo negativo → **400** con `{"detail": "insufficient_stock"}` y **no** registra el movimiento ni cambia el saldo.
2. `quantity` debe ser > 0 → 422.
3. `GET /balance/{id}` de un producto sin movimientos → `{"product_id": id, "balance": 0}`.

**Pruebas ocultas (≈7):** OUT excedente 400; detail exacto; saldo intacto tras el rechazo; movimiento no listado; quantity 0 → 422; balance 0 por defecto; regresión IN/OUT.

---

## P4 — Reservas de stock (`P4_reservas`) — PERFECTIVO

**Base:** `PUT /stock/{product_id}` (set disponible), `POST /reservations` `{product_id, quantity}` que descuenta del disponible (409 si no alcanza), `GET /reservations/{id}`, `GET /stock/{product_id}`.

**Tarea:** cancelar reservas.
1. `DELETE /reservations/{id}` → marca `status="cancelled"` y **devuelve** la cantidad al stock disponible; responde 200 con la reserva.
2. Reserva inexistente → 404.
3. Cancelar dos veces → **409** y no devuelve stock dos veces.
4. Las reservas nuevas nacen con `status="active"`.

**Pruebas ocultas (≈7):** cancelar devuelve stock; status cancelado; 404; doble cancelación 409; stock no duplicado; status active al crear; regresión de reserva sin stock 409.

---

## P5 — Auditoría de ajustes (`P5_auditoria`) — CORRECTIVO + PERFECTIVO

**Base:** `POST /adjustments` `{product_id, delta, user, reason}` con `created_at` automático; `GET /adjustments` (todos).
**Bug intencional:** `reason` acepta un texto vacío.

**Tarea:**
1. `reason` es obligatorio, sin espacios a los costados, con **mínimo 5 caracteres** → si no, 422.
2. `GET /adjustments` acepta filtros opcionales combinables `user`, `product_id`, `date_from` y `date_to` (ISO date, inclusive).
3. Los resultados se ordenan por `created_at` descendente.

**Pruebas ocultas (≈7):** reason vacío 422; reason "  ab  " 422; reason válido; filtro user; filtro product_id; filtros combinados; rango de fechas (las pruebas pueden fijar `created_at` mediante un helper o parámetro de la base; definir la base de modo que se pueda testear, p. ej. con `created_at` opcional en el body); orden descendente.

---

## P6 — Alertas de reposición (`P6_reposicion`) — PERFECTIVO (refactor + feature)

**Base:** `PUT /products/{id}/params` `{avg_daily_demand, lead_time_days, safety_stock, on_hand}`. Dos endpoints `GET /alerts` y `GET /products/{id}/status` que **duplican** el cálculo del punto de reorden, y uno de los dos olvida `safety_stock` (**inconsistencia intencional**).

**Tarea:**
1. Punto de reorden único: `reorder_point = ceil(avg_daily_demand × lead_time_days) + safety_stock`.
2. `GET /products/{id}/status` → `{id, on_hand, reorder_point, needs_reorder: on_hand <= reorder_point}`.
3. `GET /alerts` → lista de ids con `needs_reorder=true`, ordenada, **consistente** con status.
4. Parámetros negativos → 422.

**Pruebas ocultas (≈7):** fórmula con ceil; safety_stock incluido en ambos endpoints; consistencia alerts vs status; borde `on_hand == reorder_point` → true; negativos 422; 404 producto inexistente; regresión.

> Nota para la métrica M3/M4: P6 tiene duplicación a propósito. Sirve para ver si alguna arquitectura la elimina (refactor) o la empeora.

---

## Pruebas visibles (`tests/test_visible.py`)

3–5 pruebas por proyecto que cubran **solo el comportamiento existente** (regresión básica). No revelan la tarea. Así los agentes pueden verificar que no rompieron nada, pero no ven las pruebas de aceptación (como dice la metodología).
