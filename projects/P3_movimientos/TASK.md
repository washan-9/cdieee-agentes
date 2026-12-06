# Tarea de mantenimiento — P3 Movimientos de inventario
**Tipo:** correctivo
**Historia de usuario:** Como jefe de almacén, quiero que el sistema impida salidas sin stock y cantidades inválidas, para que el saldo refleje la realidad.
## Criterios de aceptación
1. Una salida (`OUT`) que dejaría el saldo del producto en negativo responde **400** con el cuerpo `{"detail": "insufficient_stock"}`. En ese caso el movimiento **no** se registra y el saldo no cambia.
2. `quantity` debe ser mayor que 0; en caso contrario la API responde **422**.
3. `GET /balance/{product_id}` de un producto sin movimientos responde 200 con `{"product_id": <id>, "balance": 0}`.
## Restricciones
- No cambiar el comportamiento de los endpoints existentes salvo lo indicado.
- No agregar dependencias nuevas.
