"""P2 — Existencias por almacén.

Registra la cantidad de cada producto en cada almacén. Almacenamiento en memoria.
"""
from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

app = FastAPI(title="P2 - Existencias por almacén")


class QuantityIn(BaseModel):
    """Cantidad a fijar para un producto en un almacén."""

    quantity: int = Field(ge=0)


class StockEntry(BaseModel):
    """Existencia de un producto en un almacén concreto."""

    product_id: int
    warehouse: str
    quantity: int


class LowStockItem(BaseModel):
    """Producto con existencia total baja."""

    product_id: int
    total: int


# Clave: (product_id, warehouse) -> cantidad
_stock: dict[tuple[int, str], int] = {}


def reset_state() -> None:
    """Limpia los datos en memoria (la usa conftest.py)."""
    _stock.clear()


def _entry(product_id: int, warehouse: str) -> StockEntry:
    """Construye la representación de una existencia."""
    return StockEntry(
        product_id=product_id,
        warehouse=warehouse,
        quantity=_stock[(product_id, warehouse)],
    )


def _sorted_keys() -> list[tuple[int, str]]:
    """Claves ordenadas por producto y luego por almacén."""
    return sorted(_stock.keys())


@app.put("/stock/{product_id}/{warehouse}", response_model=StockEntry)
def set_stock(product_id: int, warehouse: str, data: QuantityIn) -> StockEntry:
    """Fija la cantidad de un producto en un almacén (crea o reemplaza)."""
    _stock[(product_id, warehouse)] = data.quantity
    return _entry(product_id, warehouse)


@app.get("/stock", response_model=list[StockEntry])
def list_stock() -> list[StockEntry]:
    """Lista todas las existencias registradas."""
    return [_entry(pid, wh) for pid, wh in _sorted_keys()]


@app.get("/stock/low", response_model=list[LowStockItem])
def low_stock(threshold: int = Query(default=10, ge=0)) -> list[LowStockItem]:
    """Productos cuya cantidad total (suma de almacenes) es menor que threshold."""
    totals: dict[int, int] = {}
    for (pid, _wh), qty in _stock.items():
        totals[pid] = totals.get(pid, 0) + qty
    low = [LowStockItem(product_id=p, total=t) for p, t in totals.items() if t < threshold]
    return sorted(low, key=lambda item: (item.total, item.product_id))


@app.get("/stock/{product_id}", response_model=list[StockEntry])
def get_product_stock(product_id: int) -> list[StockEntry]:
    """Lista las existencias de un producto en cada almacén."""
    return [_entry(pid, wh) for pid, wh in _sorted_keys() if pid == product_id]
