# 03 — Proyectos P1–P6 (versión 2, endurecida)

> **Historial:** la versión 1 (proyectos de 64–86 líneas y 7–8 pruebas ocultas) produjo efecto techo en el piloto v1
> (M1 = 100 % en las 24 trayectorias y M3/M4 = 0). La versión 2 amplía cada proyecto y su tarea para que las métricas discriminen.
> La fuente de verdad es el código en `projects/`; este documento lo resume.

Todos: FastAPI con almacenamiento en memoria, `reset_state()`, IDs autoincrementales, pydantic v2.

| Proyecto | Tipo | `app/main.py` base | Pruebas visibles | Pruebas ocultas | Base pasa ocultas |
|---|---|---|---|---|---|
| P1 catálogo | correctivo | 164 líneas | 5 | 12 | 1/12 |
| P2 existencias | perfectivo | 162 líneas | 4 | 12 | 2/12 |
| P3 movimientos | correctivo | 145 líneas | 5 | 12 | 3/12 |
| P4 reservas | perfectivo | 137 líneas | 5 | 12 | 1/12 |
| P5 auditoría | correctivo + perfectivo | 141 líneas | 5 | 12 | 1/12 |
| P6 reposición | perfectivo (refactor + feature) | 187 líneas | 5 | 12 | 4/12 |

Criterios de diseño de la v2:
- Cada tarea afecta **varios endpoints** a la vez (p. ej. la misma regla en POST, PUT, PATCH y carga masiva), de modo que una
  solución parcial falla alguna prueba oculta.
- Criterios con casos borde explícitos en `TASK.md` (atomicidad, ids que no se consumen, desempates, rangos inclusivos, 404 vs 409 vs 422).
- `hidden_tests/` incluye pruebas de la tarea **y** de regresión. `TASK.md` no menciona nombres de pruebas.
- P6 tiene duplicación real detectable por SonarQube en la base (29.1 % de líneas duplicadas; la referencia baja a 0 %).

Formato de `TASK.md` (igual en todos): tipo, historia de usuario, criterios de aceptación numerados y restricciones
("no cambiar el comportamiento de los endpoints existentes salvo lo indicado", "no agregar dependencias nuevas").

---

## P1 — Catálogo de productos (`P1_catalogo`) — CORRECTIVO

**Base:** CRUD `{id, sku, name, price, category, active, tags}` con `POST /products`, `POST /products/bulk`,
`GET /products` (filtros `category`, `q`, `min_price`, `max_price`, `only_active`; paginación `limit`/`offset`),
`GET/PUT/PATCH/DELETE /products/{id}` y `GET /categories` (conteo y precio promedio).
**Bug:** no hay unicidad de SKU ni validación de precio.

**Tarea:** SKU normalizado (strip + mayúsculas, no vacío → 422) y único → 409 `duplicate_sku` en POST, PUT, PATCH y bulk;
conservar el propio SKU está permitido; `price > 0` en todas las vías (422 sin cambios); bulk **todo o nada**
(duplicados contra el catálogo o dentro del lote); eliminar libera el SKU.

## P2 — Existencias por almacén (`P2_existencias`) — PERFECTIVO

**Base:** almacenes `{code, name, active}` (`POST/GET /warehouses`, `PATCH /warehouses/{code}`), stock por
(producto, almacén) con `PUT/DELETE /stock/{pid}/{wh}`, `POST /stock/transfer`, `GET /stock`, `GET /stock/totals`, `GET /stock/{pid}`.

**Tarea:** `GET /stock/low?threshold&warehouse&include_inactive` → `[{product_id, total, missing}]`; total sobre almacenes
**activos** (o todos con `include_inactive`), o solo el almacén indicado (aunque esté inactivo); solo productos con registro en
los almacenes considerados; `total < threshold`; orden por total y product_id; threshold negativo → 422; almacén inexistente → 404.

## P3 — Movimientos de inventario (`P3_movimientos`) — CORRECTIVO

**Base:** `POST /movements` (IN/OUT), `GET /movements` (filtros), `GET /movements/{id}`, `POST /movements/{id}/revert`,
`GET /balance/{pid}`, `GET /balances`, `GET /products/{pid}/kardex`.
**Bugs:** saldo negativo, cantidades ≤ 0, reversiones repetidas, 404 en saldo/kárdex sin movimientos.

**Tarea:** ningún movimiento (ni reversión) deja saldo negativo → 400 `insufficient_stock` **sin rastro** (ni listado, ni kárdex,
ni id consumido); `quantity > 0`; saldo 0 y kárdex `[]` por defecto; revertir una sola vez (409 `already_reverted`);
no revertir una reversión (409 `cannot_revert_reversal`); nuevo campo `reverted_by`.

## P4 — Reservas de stock (`P4_reservas`) — PERFECTIVO

**Base:** stock `{available, reserved, consumed}` (`PUT/GET /stock/{pid}`, `GET /stock`), `POST /reservations`,
`GET /reservations` (filtros), `GET /reservations/{id}`, `POST /reservations/{id}/confirm`.

**Tarea:** `DELETE /reservations/{id}` cancela (reservado → disponible, status `cancelled`); cancelación **parcial** con
`?quantity=N` (N igual al total = cancelación total; fuera de rango → 422); 409 `already_cancelled` / `already_confirmed`;
confirmar cancelada → 409 `reservation_cancelled`; filtro `status` en el listado (valor inválido → 422).

## P5 — Auditoría de ajustes (`P5_auditoria`) — CORRECTIVO + PERFECTIVO

**Base:** `POST /adjustments` (status `pending`, `created_at` opcional), `GET /adjustments`, `GET /adjustments/{id}`,
`POST /adjustments/{id}/approve|reject`, `GET /adjustments/summary` (neto de aprobados por producto).
**Bugs:** `reason` vacío aceptado, `delta = 0` aceptado, un usuario puede revisar sus propios ajustes.

**Tarea:** `reason` ≥ 5 caracteres sin espacios laterales (se guarda recortado) y `delta ≠ 0` → 422; autoaprobación → 403
`self_approval_forbidden`; filtros combinables `user`, `product_id`, `status`, `date_from`, `date_to` (inclusivo; rango invertido → 422);
orden por `created_at` desc con desempate por id desc; paginación `limit` (1–100) y `offset` (≥ 0) después de filtrar y ordenar.

## P6 — Alertas de reposición (`P6_reposicion`) — PERFECTIVO (refactor + feature)

**Base:** `PUT /products/{id}/params` `{supplier, avg_daily_demand, lead_time_days, safety_stock, on_hand, review_period_days, active}`,
`PATCH /products/{id}/on_hand`, `GET /products/{id}/status`, `GET /alerts`, `GET /suppliers/{supplier}/alerts`, `GET /reports/reorder`.
Los cuatro endpoints de consulta **copian el mismo bloque de cálculo** (duplicación intencional) con inconsistencias:
`/alerts` olvida `safety_stock` y usa `<`; el reporte usa `round` en lugar de `ceil`; ninguno excluye inactivos.

**Tarea:** cálculo único `reorder_point = ceil(d × L) + safety_stock`, `needs_reorder = on_hand <= reorder_point`;
alertas, alertas por proveedor y reporte **solo activos**, consistentes con status y ordenados por id;
`order_qty = reorder_point + ceil(d × review_period_days) − on_hand`; parámetros negativos → 422 (también en el PATCH).

> Nota para M3/M4: P6 permite ver si una arquitectura elimina la duplicación (Δ M3 negativo) o la mantiene/empeora.

---

## Pruebas visibles (`tests/test_visible.py`)

4–5 pruebas por proyecto que cubren **solo el comportamiento existente** (regresión básica). No revelan la tarea.
Pasan tanto en la base como en la referencia.
