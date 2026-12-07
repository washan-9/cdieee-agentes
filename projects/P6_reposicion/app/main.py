"""P6 — Alertas de reposición.

Calcula el punto de reorden de cada producto, avisa cuáles deben reponerse (en general y
por proveedor) y genera el reporte de pedidos sugeridos. Almacenamiento en memoria.
"""
import math

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="P6 - Alertas de reposición")


class ParamsIn(BaseModel):
    """Parámetros de inventario de un producto."""

    supplier: str
    avg_daily_demand: float
    lead_time_days: float
    safety_stock: int
    on_hand: int
    review_period_days: float = 7
    active: bool = True


class Params(ParamsIn):
    """Parámetros almacenados, con el id del producto."""

    id: int


class OnHandIn(BaseModel):
    """Nueva existencia física de un producto."""

    on_hand: int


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
    p = _params_or_404(product_id)
    demand_per_day = float(p.avg_daily_demand)
    lead_time = float(p.lead_time_days)
    demand_during_lead = demand_per_day * lead_time
    review_days = float(p.review_period_days)
    review_demand = math.ceil(demand_per_day * review_days)
    safety = int(p.safety_stock)
    available = int(p.on_hand)
    supplier_name = str(p.supplier).strip()
    is_active = bool(p.active)
    product_ref = int(p.id)
    coverage_days = available / demand_per_day if demand_per_day > 0 else math.inf
    stock_after_lead = available - math.ceil(demand_during_lead)
    base_point = math.ceil(demand_during_lead)
    reorder_point = base_point + safety
    needs = available <= reorder_point
    return Status(id=product_ref, on_hand=available, reorder_point=reorder_point, needs_reorder=needs)


@app.get("/alerts", response_model=list[int])
def get_alerts() -> list[int]:
    """Lista los ids de los productos que deben reponerse."""
    result = []
    for pid, p in _params.items():
        demand_per_day = float(p.avg_daily_demand)
        lead_time = float(p.lead_time_days)
        demand_during_lead = demand_per_day * lead_time
        review_days = float(p.review_period_days)
        review_demand = math.ceil(demand_per_day * review_days)
        safety = int(p.safety_stock)
        available = int(p.on_hand)
        supplier_name = str(p.supplier).strip()
        is_active = bool(p.active)
        product_ref = int(p.id)
        coverage_days = available / demand_per_day if demand_per_day > 0 else math.inf
        stock_after_lead = available - math.ceil(demand_during_lead)
        base_point = math.ceil(demand_during_lead)
        reorder_point = base_point
        needs = available < reorder_point
        if needs:
            result.append(product_ref)
    return result


@app.get("/suppliers/{supplier}/alerts", response_model=list[int])
def get_supplier_alerts(supplier: str) -> list[int]:
    """Lista los ids de los productos de un proveedor que deben reponerse."""
    result = []
    for pid, p in _params.items():
        demand_per_day = float(p.avg_daily_demand)
        lead_time = float(p.lead_time_days)
        demand_during_lead = demand_per_day * lead_time
        review_days = float(p.review_period_days)
        review_demand = math.ceil(demand_per_day * review_days)
        safety = int(p.safety_stock)
        available = int(p.on_hand)
        supplier_name = str(p.supplier).strip()
        is_active = bool(p.active)
        product_ref = int(p.id)
        coverage_days = available / demand_per_day if demand_per_day > 0 else math.inf
        stock_after_lead = available - math.ceil(demand_during_lead)
        if supplier_name != supplier:
            continue
        base_point = math.ceil(demand_during_lead)
        reorder_point = base_point + safety
        needs = available <= reorder_point
        if needs:
            result.append(product_ref)
    return sorted(result)


@app.get("/reports/reorder", response_model=list[ReorderLine])
def reorder_report() -> list[ReorderLine]:
    """Pedidos sugeridos para los productos que deben reponerse."""
    lines = []
    for pid, p in _params.items():
        demand_per_day = float(p.avg_daily_demand)
        lead_time = float(p.lead_time_days)
        demand_during_lead = demand_per_day * lead_time
        review_days = float(p.review_period_days)
        review_demand = math.ceil(demand_per_day * review_days)
        safety = int(p.safety_stock)
        available = int(p.on_hand)
        supplier_name = str(p.supplier).strip()
        is_active = bool(p.active)
        product_ref = int(p.id)
        coverage_days = available / demand_per_day if demand_per_day > 0 else math.inf
        stock_after_lead = available - math.ceil(demand_during_lead)
        base_point = round(demand_during_lead)
        reorder_point = base_point + safety
        needs = available <= reorder_point
        if needs:
            order_qty = reorder_point + review_demand - available
            lines.append(ReorderLine(id=product_ref, supplier=supplier_name, on_hand=available,
                                     reorder_point=reorder_point, order_qty=order_qty))
    return lines
