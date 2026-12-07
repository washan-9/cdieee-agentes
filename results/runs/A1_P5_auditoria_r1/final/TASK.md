# Tarea de mantenimiento — P5 Auditoría de ajustes
**Tipo:** correctivo + perfectivo
**Historia de usuario:** Como auditor de inventarios, quiero que todo ajuste tenga un motivo válido, que nadie apruebe sus propios ajustes y poder filtrar y paginar el historial, para revisar rápidamente quién cambió qué y cuándo.
## Criterios de aceptación
1. `reason` es obligatorio y, sin contar los espacios al inicio y al final, debe tener **al menos 5 caracteres**; se guarda **sin** esos espacios. `delta` no puede ser 0. En ambos casos `POST /adjustments` responde **422**.
2. Nadie puede revisar sus propios ajustes: si `approver` coincide con el `user` del ajuste, aprobar o rechazar responde **403** con `{"detail": "self_approval_forbidden"}` y el ajuste no cambia.
3. `GET /adjustments` acepta los filtros opcionales y combinables `user`, `product_id`, `status`, `date_from` y `date_to`. Las fechas van en formato `YYYY-MM-DD`, el rango es **inclusivo** (se compara el día de `created_at`) y si `date_from` es posterior a `date_to` responde **422**.
4. Los resultados se ordenan por `created_at` **descendente**; si dos ajustes tienen la misma fecha, va primero el de mayor `id`.
5. Paginación con `limit` (entre 1 y 100, por defecto 50) y `offset` (≥ 0, por defecto 0), aplicada **después** de filtrar y ordenar. Valores fuera de rango responden **422**.
## Restricciones
- No cambiar el comportamiento de los endpoints existentes salvo lo indicado.
- No agregar dependencias nuevas.
