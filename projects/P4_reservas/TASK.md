# Tarea de mantenimiento — P4 Reservas de stock
**Tipo:** perfectivo
**Historia de usuario:** Como vendedor, quiero poder cancelar reservas total o parcialmente, para liberar el stock que el cliente ya no necesita.
## Criterios de aceptación
1. Las reservas pueden tener `status` `"active"`, `"confirmed"` o `"cancelled"`.
2. `DELETE /reservations/{id}` cancela una reserva **activa**: la cantidad vuelve de *reservado* a *disponible* en el stock del producto, el `status` pasa a `"cancelled"` y responde 200 con la reserva.
3. Cancelación parcial: `DELETE /reservations/{id}?quantity=N` libera solo `N` unidades (vuelven a disponible), la reserva sigue `"active"` con su `quantity` reducida en `N`. Si `N` es igual a la cantidad reservada, equivale a una cancelación total (la reserva queda `"cancelled"` conservando su cantidad original). `N` mayor que la cantidad reservada, o menor que 1, responde **422** sin cambios.
4. Errores: reserva inexistente → **404**; cancelar una reserva ya cancelada → **409** `{"detail": "already_cancelled"}`; cancelar una reserva confirmada → **409** `{"detail": "already_confirmed"}`. En ningún caso se devuelve stock dos veces.
5. Confirmar una reserva cancelada responde **409** `{"detail": "reservation_cancelled"}` sin tocar el stock.
6. `GET /reservations` acepta el filtro opcional `status`; un valor fuera de los tres estados responde **422**.
## Restricciones
- No cambiar el comportamiento de los endpoints existentes salvo lo indicado.
- No agregar dependencias nuevas.
