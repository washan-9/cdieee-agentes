# Tarea de mantenimiento — P2 Existencias por almacén
**Tipo:** perfectivo
**Historia de usuario:** Como planificador de compras, quiero consultar qué productos tienen poca existencia total, para decidir qué reponer.
## Criterios de aceptación
1. Nuevo endpoint `GET /stock/low?threshold=N` que devuelve los productos cuya cantidad **total** (suma de todos sus almacenes) sea **estrictamente menor** que `threshold`.
2. Formato de respuesta: `[{"product_id": int, "total": int}]`, ordenado por `total` ascendente y, en caso de empate, por `product_id` ascendente.
3. `threshold` es opcional y vale 10 por defecto. Si es negativo, la API responde **422**.
4. Si ningún producto está por debajo del umbral, devuelve una lista vacía.
## Restricciones
- No cambiar el comportamiento de los endpoints existentes salvo lo indicado.
- No agregar dependencias nuevas.
