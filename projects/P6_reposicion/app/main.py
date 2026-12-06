"""P6 — Alertas de reposición.

Calcula el punto de reorden de cada producto y avisa cuáles deben reponerse.
Almacenamiento en memoria.
"""
import math

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="P6 - Alertas de reposición")


class ParamsIn(BaseModel):
    """Parámetros de inventario de un producto."""

    avg_daily_demand: float
    lead_time_days: float
    safety_stock: int
    on_hand: int


class Params(ParamsIn):
    """Parámetros almacenados, con el id del producto."""

    id: int


class Status(BaseModel):
    """Estado de reposición de un producto."""

    id: int
    on_hand: int
    reorder_point: int
    needs_reorder: bool


_params: dict[int, Params] = {}


def reset_state() -> None:
    """Limpia los datos en memoria (la usa conftest.py)."""
    _params.clear()


@app.put("/products/{product_id}/params", response_model=Params)
def set_params(product_id: int, data: ParamsIn) -> Params:
    """Registra o reemplaza los parámetros de inventario de un producto."""
    params = Params(id=product_id, **data.model_dump())
    _params[product_id] = params
    return params


@app.get("/alerts", response_model=list[int])
def get_alerts() -> list[int]:
    """Lista los ids de los productos que deben reponerse."""
    result = []
    for pid, p in _params.items():
        demand_during_lead = p.avg_daily_demand * p.lead_time_days
        reorder_point = math.ceil(demand_during_lead)
        if p.on_hand < reorder_point:
            result.append(pid)
    return result


@app.get("/products/{product_id}/status", response_model=Status)
def get_status(product_id: int) -> Status:
    """Devuelve el punto de reorden y si el producto debe reponerse."""
    p = _params.get(product_id)
    if p is None:
        raise HTTPException(status_code=404, detail="product_not_found")
    demand_during_lead = p.avg_daily_demand * p.lead_time_days
    reorder_point = math.ceil(demand_during_lead) + p.safety_stock
    return Status(
        id=product_id,
        on_hand=p.on_hand,
        reorder_point=reorder_point,
        needs_reorder=p.on_hand <= reorder_point,
    )
