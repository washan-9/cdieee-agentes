# Tarea de mantenimiento — P1 Catálogo de productos
**Tipo:** correctivo
**Historia de usuario:** Como encargado del catálogo, quiero que el sistema rechace productos con SKU repetido o precio inválido en cualquier vía de alta o modificación, para mantener el catálogo consistente.
## Criterios de aceptación
1. El SKU se guarda **normalizado**: sin espacios al inicio ni al final y en mayúsculas (`"  ab-1 "` se guarda como `"AB-1"`). Un SKU que queda vacío tras quitar los espacios responde **422**.
2. El SKU es **único** comparando su forma normalizada. Si una operación dejaría dos productos con el mismo SKU, responde **409** con el cuerpo `{"detail": "duplicate_sku"}`. Aplica a `POST /products`, `PUT /products/{id}`, `PATCH /products/{id}` y `POST /products/bulk`.
3. Actualizar un producto conservando su propio SKU (aunque cambien mayúsculas o espacios) está permitido.
4. `price` debe ser **mayor que 0** en todas las operaciones que lo reciben (alta, reemplazo, actualización parcial y carga masiva); en caso contrario responde **422** y no se modifica nada.
5. `POST /products/bulk` es **todo o nada**: si algún elemento es inválido o su SKU se repite (contra el catálogo o dentro del mismo lote), no se crea ninguno.
6. Al eliminar un producto, su SKU queda libre para volver a usarse.
## Restricciones
- No cambiar el comportamiento de los endpoints existentes salvo lo indicado.
- No agregar dependencias nuevas.
