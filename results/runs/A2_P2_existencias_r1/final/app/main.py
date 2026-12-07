"""P2 — Existencias por almacén.

Registra almacenes (activos o inactivos) y la cantidad de cada producto en cada almacén.
Permite transferir stock entre almacenes y consultar totales. Almacenamiento en memoria.
"""
from fastapi import FastAPI, HTTPException, Query, Response
from pydantic import BaseModel, Field

app = FastAPI(title="P2 - Existencias por almacén")


class WarehouseIn(BaseModel):
    """Almacén que se registra."""

    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    active: bool = True


class WarehousePatch(BaseModel):
    """Cambios parciales de un almacén."""

    name: str | None = Field(default=None, min_length=1)
    active: bool | None = None


class QuantityIn(BaseModel):
    """Cantidad a fijar para un producto en un almacén."""

    quantity: int = Field(ge=0)


class StockEntry(BaseModel):
    """Existencia de un producto en un almacén concreto."""

    product_id: int
    warehouse: str
    quantity: int


class TransferIn(BaseModel):
    """Transferencia de unidades de un almacén a otro."""

    product_id: int
    from_warehouse: str
    to_warehouse: str
    quantity: int = Field(gt=0)


class ProductTotal(BaseModel):
    """Cantidad total de un producto sumando todos los almacenes."""

    product_id: int
    total: int


class LowStockItem(BaseModel):
    """Producto con existencia total por debajo del umbral indicado."""

    product_id: int
    total: int
    missing: int


_warehouses: dict[str, WarehouseIn] = {}
# Clave: (product_id, código de almacén) -> cantidad
_stock: dict[tuple[int, str], int] = {}


def reset_state() -> None:
    """Limpia los datos en memoria (la usa conftest.py)."""
    _warehouses.clear()
    _stock.clear()


def _warehouse_or_404(code: str) -> WarehouseIn:
    """Devuelve el almacén o lanza 404 si no existe."""
    warehouse = _warehouses.get(code)
    if warehouse is None:
        raise HTTPException(status_code=404, detail="warehouse_not_found")
    return warehouse


def _entry(product_id: int, warehouse: str) -> StockEntry:
    """Construye la representación de una existencia."""
    return StockEntry(product_id=product_id, warehouse=warehouse,
                      quantity=_stock[(product_id, warehouse)])


def _sorted_keys() -> list[tuple[int, str]]:
    """Claves ordenadas por producto y luego por almacén."""
    return sorted(_stock.keys())


def _totals(warehouses: set[str] | None = None) -> dict[int, int]:
    """Suma las cantidades por producto; si se indican almacenes, solo esos."""
    totals: dict[int, int] = {}
    for (pid, wh), qty in _stock.items():
        if warehouses is None or wh in warehouses:
            totals[pid] = totals.get(pid, 0) + qty
    return totals


@app.post("/warehouses", status_code=201, response_model=WarehouseIn)
def create_warehouse(data: WarehouseIn) -> WarehouseIn:
    """Registra un almacén nuevo (el código no se puede repetir)."""
    if data.code in _warehouses:
        raise HTTPException(status_code=409, detail="warehouse_exists")
    _warehouses[data.code] = data
    return data


@app.get("/warehouses", response_model=list[WarehouseIn])
def list_warehouses() -> list[WarehouseIn]:
    """Lista los almacenes ordenados por código."""
    return [_warehouses[code] for code in sorted(_warehouses)]


@app.patch("/warehouses/{code}", response_model=WarehouseIn)
def update_warehouse(code: str, data: WarehousePatch) -> WarehouseIn:
    """Modifica el nombre o el estado (activo/inactivo) de un almacén."""
    current = _warehouse_or_404(code)
    updated = current.model_copy(update=data.model_dump(exclude_unset=True))
    _warehouses[code] = updated
    return updated


@app.put("/stock/{product_id}/{warehouse}", response_model=StockEntry)
def set_stock(product_id: int, warehouse: str, data: QuantityIn) -> StockEntry:
    """Fija la cantidad de un producto en un almacén existente (crea o reemplaza)."""
    _warehouse_or_404(warehouse)
    _stock[(product_id, warehouse)] = data.quantity
    return _entry(product_id, warehouse)


@app.delete("/stock/{product_id}/{warehouse}", status_code=204)
def delete_stock(product_id: int, warehouse: str) -> Response:
    """Elimina el registro de existencia de un producto en un almacén."""
    if (product_id, warehouse) not in _stock:
        raise HTTPException(status_code=404, detail="stock_not_found")
    del _stock[(product_id, warehouse)]
    return Response(status_code=204)


@app.post("/stock/transfer", response_model=list[StockEntry])
def transfer_stock(data: TransferIn) -> list[StockEntry]:
    """Mueve unidades entre dos almacenes distintos; devuelve ambos registros."""
    _warehouse_or_404(data.from_warehouse)
    _warehouse_or_404(data.to_warehouse)
    if data.from_warehouse == data.to_warehouse:
        raise HTTPException(status_code=422, detail="same_warehouse")
    source = (data.product_id, data.from_warehouse)
    target = (data.product_id, data.to_warehouse)
    if _stock.get(source, 0) < data.quantity:
        raise HTTPException(status_code=409, detail="insufficient_stock")
    _stock[source] -= data.quantity
    _stock[target] = _stock.get(target, 0) + data.quantity
    return [_entry(*source), _entry(*target)]


@app.get("/stock", response_model=list[StockEntry])
def list_stock(warehouse: str | None = None) -> list[StockEntry]:
    """Lista todas las existencias, opcionalmente de un solo almacén."""
    return [_entry(pid, wh) for pid, wh in _sorted_keys() if warehouse is None or wh == warehouse]


@app.get("/stock/totals", response_model=list[ProductTotal])
def stock_totals() -> list[ProductTotal]:
    """Cantidad total por producto sumando todos los almacenes."""
    totals = _totals()
    return [ProductTotal(product_id=pid, total=totals[pid]) for pid in sorted(totals)]


@app.get("/stock/low", response_model=list[LowStockItem])
def low_stock(
    threshold: int = Query(default=10, ge=0),
    warehouse: str | None = None,
    include_inactive: bool = False,
) -> list[LowStockItem]:
    """Productos cuyo total en los almacenes considerados es menor que el umbral.

    Sin `warehouse` se suman los almacenes activos (y los inactivos si
    `include_inactive`); con `warehouse` se considera solo ese almacén, esté
    activo o no. `missing` indica cuántas unidades faltan para el umbral.
    """
    if warehouse is not None:
        _warehouse_or_404(warehouse)
        considered = {warehouse}
    else:
        considered = {code for code, wh in _warehouses.items()
                      if include_inactive or wh.active}
    items = [LowStockItem(product_id=pid, total=total, missing=threshold - total)
             for pid, total in _totals(considered).items() if total < threshold]
    items.sort(key=lambda item: (item.total, item.product_id))
    return items


@app.get("/stock/{product_id}", response_model=list[StockEntry])
def get_product_stock(product_id: int) -> list[StockEntry]:
    """Lista las existencias de un producto en cada almacén."""
    return [_entry(pid, wh) for pid, wh in _sorted_keys() if pid == product_id]
