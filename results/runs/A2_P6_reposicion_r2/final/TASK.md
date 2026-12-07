# Tarea de mantenimiento — P6 Alertas de reposición
**Tipo:** perfectivo
**Historia de usuario:** Como responsable de compras, quiero que el estado, las alertas y el reporte de pedidos usen exactamente el mismo cálculo, para confiar en lo que muestra el sistema.
## Criterios de aceptación
1. Existe un **único** cálculo del punto de reorden, usado por todos los endpoints: `reorder_point = ceil(avg_daily_demand × lead_time_days) + safety_stock`. Un producto debe reponerse (`needs_reorder`) si `on_hand <= reorder_point`.
2. `GET /products/{id}/status` responde `{id, on_hand, reorder_point, needs_reorder}` para cualquier producto registrado (activo o no). Un producto inexistente responde 404.
3. `GET /alerts`, `GET /suppliers/{supplier}/alerts` y `GET /reports/reorder` incluyen **solo productos activos** que deben reponerse, son **consistentes** con `status` y están ordenados por id ascendente.
4. En el reporte, `order_qty = reorder_point + ceil(avg_daily_demand × review_period_days) − on_hand`.
5. Ningún parámetro numérico (`avg_daily_demand`, `lead_time_days`, `safety_stock`, `on_hand`, `review_period_days`) puede ser negativo, tampoco al actualizar la existencia con `PATCH /products/{id}/on_hand`; en ese caso la API responde **422**.
## Restricciones
- No cambiar el comportamiento de los endpoints existentes salvo lo indicado.
- No agregar dependencias nuevas.
