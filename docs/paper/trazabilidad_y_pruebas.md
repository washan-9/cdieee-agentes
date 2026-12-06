# Diseño de las pruebas ocultas, trazabilidad y cobertura (proyectos v2)

Material para el paper (Metodología → "Instrumentos"). Fuente: `projects/*/TASK.md` y `projects/*/hidden_tests/test_hidden.py`.

## 1. Diseño de las pruebas ocultas

- **Nivel:** pruebas de aceptación a nivel de API (caja negra), ejecutadas con `pytest` y el `TestClient` de FastAPI.
- **Técnicas de caja negra:**
  - *Particiones de equivalencia:* SKU con distintas mayúsculas/espacios (P1); almacenes activos vs. inactivos (P2);
    movimientos IN/OUT y reversiones (P3); reservas activas/confirmadas/canceladas (P4); filtros combinados (P5);
    productos activos vs. inactivos (P6).
  - *Valores límite:* `price = 0` y negativo (P1); `threshold` con total = umbral (P2, estricto); OUT que deja saldo exactamente 0 (P3);
    cancelación parcial con `N = cantidad` y `N = cantidad + 1` (P4); `limit = 0/101`, `offset = −1`, rango de fechas inclusivo
    con hora 23:30 (P5); `on_hand == reorder_point` y `ceil` vs. `round` en 6.3 (P6).
- **Regresión:** cada suite incluye al menos una prueba de los endpoints existentes que la tarea no debe romper.
- **Oráculo independiente:** las pruebas visibles (`tests/`) solo cubren comportamiento existente y sirven al agente como retroalimentación;
  las ocultas nunca se exponen (las herramientas del agente rechazan cualquier ruta con `hidden_tests` o `_reference`), lo que reduce
  el riesgo de sobreajuste a las pruebas visibles.

## 2. Cobertura de las pruebas ocultas sobre la solución de referencia

`pytest hidden_tests --cov=app --cov-branch` con `_reference/main.py` como `app/main.py`:

| Proyecto | Sentencias | Ramas | Cobertura (sentencias + ramas) |
|---|---|---|---|
| P1 catálogo | 116 | 28 | 94 % |
| P2 existencias | 107 | 18 | 90 % |
| P3 movimientos | 82 | 12 | 98 % |
| P4 reservas | 95 | 18 | 97 % |
| P5 auditoría | 93 | 16 | 98 % |
| P6 reposición | 69 | 4 | 97 % |

Las líneas no cubiertas corresponden a endpoints auxiliares no relacionados con la tarea (p. ej. listados sin filtros).

## 3. Matriz de trazabilidad criterio de aceptación → prueba oculta

Los números de criterio corresponden a `TASK.md` de cada proyecto. "Reg." = prueba de regresión.

### P1 — Catálogo
| Criterio | Pruebas ocultas |
|---|---|
| 1. SKU normalizado / no vacío | `test_sku_normalizado_y_no_vacio`, `test_patch_sku_de_otro_409_y_normaliza`, `test_bulk_valido_normaliza` |
| 2. SKU único → 409 `duplicate_sku` (POST, PUT, PATCH, bulk) | `test_post_sku_duplicado_409_con_detail`, `test_post_sku_duplicado_mayusculas_y_espacios_409`, `test_put_sku_de_otro_409_y_propio_200`, `test_patch_sku_de_otro_409_y_normaliza` |
| 3. Conservar el propio SKU | `test_put_sku_de_otro_409_y_propio_200`, `test_patch_sku_de_otro_409_y_normaliza` |
| 4. `price > 0` en todas las vías | `test_precio_invalido_422_en_post_put_patch`, `test_bulk_precio_invalido_es_atomico` |
| 5. Bulk todo o nada | `test_bulk_duplicado_dentro_del_lote_es_atomico`, `test_bulk_duplicado_con_existente_es_atomico`, `test_bulk_precio_invalido_es_atomico` |
| 6. Eliminar libera el SKU | `test_eliminar_libera_el_sku` |
| Reg. | `test_regresion_busqueda_y_categorias` |

### P2 — Existencias
| Criterio | Pruebas ocultas |
|---|---|
| 1. Endpoint y parámetros | todas |
| 2. Almacenes considerados (activos / include_inactive / warehouse) | `test_suma_entre_almacenes_activos`, `test_excluye_almacenes_inactivos_por_defecto`, `test_include_inactive`, `test_filtro_por_almacen`, `test_filtro_por_almacen_inactivo_cuenta` |
| 3. Solo productos con registro; total < threshold | `test_producto_solo_en_inactivos_no_aparece`, `test_threshold_por_defecto_10_y_estricto`, `test_refleja_transferencias_y_borrados` |
| 4. Formato `missing` y orden | `test_orden_y_desempate`, `test_suma_entre_almacenes_activos` |
| 5. 422 / 404 | `test_threshold_negativo_422`, `test_almacen_inexistente_404` |
| Reg. | `test_regresion_endpoints_existentes` |

### P3 — Movimientos
| Criterio | Pruebas ocultas |
|---|---|
| 1. Sin saldo negativo, sin rastro, id no consumido | `test_out_excedente_400_con_detail`, `test_out_rechazado_no_deja_rastro`, `test_ids_no_se_consumen_al_rechazar`, `test_revertir_entrada_sin_saldo_400` |
| 2. `quantity > 0` | `test_quantity_no_positiva_422` |
| 3. Saldo 0 y kárdex vacío por defecto | `test_balance_y_kardex_sin_movimientos` |
| 4. Revertir una sola vez | `test_revertir_dos_veces_409` |
| 5. No revertir una reversión | `test_no_se_revierte_una_reversion` |
| 6. Campo `reverted_by` | `test_reverted_by` |
| Reg. | `test_revertir_salida_devuelve_stock`, `test_revertir_inexistente_404`, `test_regresion_saldos_y_salida_hasta_cero` |

### P4 — Reservas
| Criterio | Pruebas ocultas |
|---|---|
| 1–2. Estados y cancelación total | `test_cancelar_devuelve_stock_y_marca_estado`, `test_stock_liberado_se_puede_reservar` |
| 3. Cancelación parcial | `test_cancelacion_parcial`, `test_cancelacion_parcial_y_luego_confirmar`, `test_cancelacion_parcial_por_el_total_cancela`, `test_cancelacion_parcial_invalida_422` |
| 4. 404 / 409 sin devolver stock dos veces | `test_cancelar_inexistente_404`, `test_doble_cancelacion_409_sin_duplicar_stock`, `test_cancelar_confirmada_409` |
| 5. Confirmar cancelada → 409 | `test_confirmar_cancelada_409` |
| 6. Filtro `status` | `test_filtro_por_estado` |
| Reg. | `test_regresion_confirmacion_y_sin_stock` |

### P5 — Auditoría
| Criterio | Pruebas ocultas |
|---|---|
| 1. `reason` ≥ 5 (recortado) y `delta ≠ 0` | `test_reason_invalido_422`, `test_reason_valido_se_guarda_recortado`, `test_delta_cero_422` |
| 2. Sin autoaprobación → 403 | `test_no_autoaprobacion_403` |
| 3. Filtros combinables y rango de fechas | `test_filtros_user_product_status`, `test_rango_de_fechas_inclusivo`, `test_rango_de_fechas_invertido_422` |
| 4. Orden descendente con desempate | `test_orden_descendente_por_fecha_y_desempate` |
| 5. Paginación | `test_paginacion_despues_de_ordenar`, `test_paginacion_limites_422`, `test_paginacion_combinada_con_filtros` |
| Reg. | `test_regresion_resumen_y_revision` |

### P6 — Reposición
| Criterio | Pruebas ocultas |
|---|---|
| 1. Fórmula única con `ceil` y `<=` | `test_formula_con_ceil_y_safety`, `test_safety_stock_en_alertas`, `test_borde_on_hand_igual_a_punto_de_reorden`, `test_reporte_usa_ceil` |
| 2. `status` para activos e inactivos; 404 | `test_inactivos_fuera_de_alertas_y_reporte`, `test_regresion_404` |
| 3. Solo activos, consistencia y orden | `test_consistencia_entre_endpoints`, `test_listas_ordenadas_por_id`, `test_inactivos_fuera_de_alertas_y_reporte` |
| 4. `order_qty` | `test_order_qty`, `test_reporte_usa_ceil` |
| 5. Negativos → 422 | `test_parametros_negativos_422`, `test_on_hand_negativo_en_patch_422` |
| Reg. | `test_regresion_registro`, `test_regresion_404` |
