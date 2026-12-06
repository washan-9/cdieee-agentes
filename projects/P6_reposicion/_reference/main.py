"""P6 — Alertas de reposición.

Calcula el punto de reorden de cada producto, avisa cuáles deben reponerse (en general y
por proveedor) y genera el reporte de pedidos sugeridos. Almacenamiento en memoria.
"""
import math

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="P6 - Alertas de reposición")


class ParamsIn(BaseModel):
    """Parámetros de inventario de un producto (cantidades y tiempos no negativos)."""

    supplier: str
    avg_daily_demand: float = Field(ge=0)
    lead_time_days: float = Field(ge=0)
    safety_stock: int = Field(ge=0)
    on_hand: int = Field(ge=0)
    review_period_days: float = Field(default=7, ge=0)
    active: bool = True


class Params(ParamsIn):
    """Parámetros almacenados, con el id del producto."""

    id: int


class OnHandIn(BaseModel):
    """Nueva existencia física de un producto."""

    on_hand: int = Field(ge=0)


class Status(BaseModel):
    """Estado de reposición de un producto."""

    id: int
    on_hand: int
    reorder_point: int
    needs_reorder: bool


class ReorderLine(BaseModel):
    """Línea del reporte de pedidos sugeridos."""

    id: int
    supplier: str
    on_hand: int
    reorder_point: int
    order_qty: int


_params: dict[int, Params] = {}


def reset_state() -> None:
    """Limpia los datos en memoria (la usa conftest.py)."""
    _params.clear()


def _params_or_404(product_id: int) -> Params:
    """Devuelve los parámetros del producto o lanza 404."""
    p = _params.get(product_id)
    if p is None:
        raise HTTPException(status_code=404, detail="product_not_found")
    return p


def _reorder_point(p: Params) -> int:
    """Punto de reorden único: ceil(demanda diaria × lead time) + stock de seguridad."""
    return math.ceil(p.avg_daily_demand * p.lead_time_days) + p.safety_stock


def _status(p: Params) -> Status:
    reorder_point = _reorder_point(p)
    return Status(id=p.id, on_hand=p.on_hand, reorder_point=reorder_point,
                  needs_reorder=p.on_hand <= reorder_point)


def _pending(supplier: str | None = None) -> list[Params]:
    """Productos activos que deben reponerse (opcionalmente de un proveedor), por id."""
    return [
        p for pid, p in sorted(_params.items())
        if p.active and (supplier is None or p.supplier == supplier) and _status(p).needs_reorder
    ]


@app.put("/products/{product_id}/params", response_model=Params)
def set_params(product_id: int, data: ParamsIn) -> Params:
    """Registra o reemplaza los parámetros de inventario de un producto."""
    params = Params(id=product_id, **data.model_dump())
    _params[product_id] = params
    return params


@app.patch("/products/{product_id}/on_hand", response_model=Params)
def update_on_hand(product_id: int, data: OnHandIn) -> Params:
    """Actualiza la existencia física de un producto."""
    p = _params_or_404(product_id)
    p.on_hand = data.on_hand
    return p


@app.get("/products/{product_id}/status", response_model=Status)
def get_status(product_id: int) -> Status:
    """Devuelve el punto de reorden y si el producto debe reponerse."""
    return _status(_params_or_404(product_id))


@app.get("/alerts", response_model=list[int])
def get_alerts() -> list[int]:
    """Ids de los productos activos que deben reponerse."""
    return [p.id for p in _pending()]


@app.get("/suppliers/{supplier}/alerts", response_model=list[int])
def get_supplier_alerts(supplier: str) -> list[int]:
    """Ids de los productos activos de un proveedor que deben reponerse."""
    return [p.id for p in _pending(supplier)]


@app.get("/reports/reorder", response_model=list[ReorderLine])
def reorder_report() -> list[ReorderLine]:
    """Pedidos sugeridos para los productos activos que deben reponerse."""
    lines = []
    for p in _pending():
        reorder_point = _reorder_point(p)
        review_demand = math.ceil(p.avg_daily_demand * p.review_period_days)
        lines.append(ReorderLine(id=p.id, supplier=p.supplier, on_hand=p.on_hand,
                                 reorder_point=reorder_point,
                                 order_qty=reorder_point + review_demand - p.on_hand))
    return lines
