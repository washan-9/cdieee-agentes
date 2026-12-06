# Tarea de mantenimiento — P6 Alertas de reposición
**Tipo:** perfectivo
**Historia de usuario:** Como responsable de compras, quiero que las alertas de reposición y el estado de cada producto usen el mismo cálculo, para confiar en lo que muestra el sistema.
## Criterios de aceptación
1. Existe un único cálculo del punto de reorden: `reorder_point = ceil(avg_daily_demand × lead_time_days) + safety_stock`.
2. `GET /products/{id}/status` responde `{id, on_hand, reorder_point, needs_reorder}`, donde `needs_reorder` es verdadero si `on_hand <= reorder_point`. Un producto inexistente responde 404.
3. `GET /alerts` devuelve la lista de ids con `needs_reorder = true`, ordenada de forma ascendente y **consistente** con `GET /products/{id}/status`.
4. Ningún parámetro (`avg_daily_demand`, `lead_time_days`, `safety_stock`, `on_hand`) puede ser negativo; en ese caso la API responde **422**.
## Restricciones
- No cambiar el comportamiento de los endpoints existentes salvo lo indicado.
- No agregar dependencias nuevas.
