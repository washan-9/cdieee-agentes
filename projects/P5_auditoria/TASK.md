# Tarea de mantenimiento — P5 Auditoría de ajustes
**Tipo:** correctivo + perfectivo
**Historia de usuario:** Como auditor de inventarios, quiero que todo ajuste tenga un motivo válido y poder filtrar los ajustes, para revisar rápidamente quién cambió qué y cuándo.
## Criterios de aceptación
1. `reason` es obligatorio y, sin contar los espacios al inicio y al final, debe tener **al menos 5 caracteres**. En caso contrario, `POST /adjustments` responde **422**.
2. `GET /adjustments` acepta los filtros opcionales y combinables `user`, `product_id`, `date_from` y `date_to`. Las fechas van en formato ISO (`YYYY-MM-DD`) y el rango es **inclusivo** (se compara el día de `created_at`).
3. Los resultados de `GET /adjustments` se ordenan por `created_at` de forma **descendente** (el más reciente primero).
## Restricciones
- No cambiar el comportamiento de los endpoints existentes salvo lo indicado.
- No agregar dependencias nuevas.
