# Tarea de mantenimiento — P1 Catálogo de productos
**Tipo:** correctivo
**Historia de usuario:** Como encargado del catálogo, quiero que el sistema rechace productos con SKU repetido o precio inválido, para mantener el catálogo consistente.
## Criterios de aceptación
1. El SKU es único sin distinguir mayúsculas y minúsculas (`ab-1` y `AB-1` son el mismo SKU). Crear o actualizar un producto con un SKU que ya usa **otro** producto responde **409**.
2. Actualizar un producto manteniendo su propio SKU (aunque cambien las mayúsculas) está permitido.
3. `price` debe ser mayor que 0; en caso contrario la API responde **422**, tanto al crear como al actualizar.
4. El SKU se guarda normalizado en mayúsculas.
## Restricciones
- No cambiar el comportamiento de los endpoints existentes salvo lo indicado.
- No agregar dependencias nuevas.
