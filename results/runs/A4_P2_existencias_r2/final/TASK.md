# Tarea de mantenimiento — P2 Existencias por almacén
**Tipo:** perfectivo
**Historia de usuario:** Como planificador de compras, quiero consultar qué productos tienen poca existencia en los almacenes operativos, para decidir qué reponer y en qué cantidad.
## Criterios de aceptación
1. Nuevo endpoint `GET /stock/low` con parámetros opcionales `threshold` (entero, por defecto 10), `warehouse` (código de almacén) e `include_inactive` (booleano, por defecto `false`).
2. Para cada producto se calcula su **total** sumando las cantidades de los **almacenes considerados**:
   - sin `warehouse`: todos los almacenes **activos** (y también los inactivos si `include_inactive=true`);
   - con `warehouse`: **solo** ese almacén, esté activo o no.
3. Solo se consideran productos con al menos un registro de stock en los almacenes considerados (aunque su cantidad sea 0). Se devuelven los que tengan total **estrictamente menor** que `threshold`.
4. Formato: `[{"product_id": int, "total": int, "missing": int}]`, donde `missing = threshold - total`. Orden: `total` ascendente y, en caso de empate, `product_id` ascendente.
5. `threshold` negativo responde **422**. Un `warehouse` que no existe responde **404**.
## Restricciones
- No cambiar el comportamiento de los endpoints existentes salvo lo indicado.
- No agregar dependencias nuevas.
