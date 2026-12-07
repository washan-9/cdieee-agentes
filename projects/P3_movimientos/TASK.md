# Tarea de mantenimiento — P3 Movimientos de inventario
**Tipo:** correctivo
**Historia de usuario:** Como jefe de almacén, quiero que el sistema impida saldos negativos, cantidades inválidas y reversiones incorrectas, para que el saldo y el kárdex reflejen la realidad.
## Criterios de aceptación
1. Ninguna operación puede dejar el saldo de un producto en negativo. Si un movimiento (incluida una reversión) lo haría, la API responde **400** con `{"detail": "insufficient_stock"}` y **no deja rastro**: no se registra el movimiento, el saldo no cambia, no aparece en listados ni en el kárdex y su id no se consume (el siguiente movimiento aceptado recibe el id consecutivo).
2. `quantity` debe ser mayor que 0; en caso contrario responde **422**.
3. `GET /balance/{product_id}` de un producto sin movimientos responde 200 con `{"product_id": <id>, "balance": 0}`, y `GET /products/{product_id}/kardex` responde 200 con `[]`.
4. Un movimiento solo puede revertirse **una vez**: un segundo intento responde **409** con `{"detail": "already_reverted"}`.
5. Una reversión no puede revertirse: responde **409** con `{"detail": "cannot_revert_reversal"}`.
6. Los movimientos exponen el campo `reverted_by`: el id de la reversión que los anuló, o `null` si no fueron revertidos.
## Restricciones
- No cambiar el comportamiento de los endpoints existentes salvo lo indicado.
- No agregar dependencias nuevas.
