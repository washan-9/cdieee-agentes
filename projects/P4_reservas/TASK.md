# Tarea de mantenimiento — P4 Reservas de stock
**Tipo:** perfectivo
**Historia de usuario:** Como vendedor, quiero poder cancelar una reserva, para liberar el stock que ya no necesita el cliente.
## Criterios de aceptación
1. Toda reserva tiene un campo `status`. Las reservas nuevas nacen con `status="active"`.
2. `DELETE /reservations/{id}` cancela la reserva: cambia su `status` a `"cancelled"`, **devuelve** su cantidad al stock disponible del producto y responde 200 con la reserva actualizada.
3. Cancelar una reserva que no existe responde **404**.
4. Cancelar una reserva ya cancelada responde **409** y **no** devuelve el stock otra vez.
## Restricciones
- No cambiar el comportamiento de los endpoints existentes salvo lo indicado.
- No agregar dependencias nuevas.
