"""P6 — Alertas de reposición.

Calcula el punto de reorden de cada producto, avisa cuáles deben reponerse (en general y
por proveedor) y genera el reporte de pedidos sugeridos. Almacenamiento en memoria.
"""
import math

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

app = FastAPI(title="P6 - Alertas de reposición")


class ParamsIn(BaseModel):
    """Parámetros de inventario de un producto."""

    supplier: str
    avg_daily_demand: float = Field(ge=0, allow_inf_nan=False)
    lead_time_days: float = Field(ge=0, allow_inf_nan=False)
    safety_stock: int = Field(ge=0)
    on_hand: int = Field(ge=0)
    review_period_days: float = Field(default=7, ge=0, allow_inf_nan=False)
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


def _json_safe(value):
    """Reemplaza floats no finitos por texto: inf/NaN no son JSON válido."""
    if isinstance(value, float) and not math.isfinite(value):
        return str(value)
    if isinstance(value, dict):
        return {k: _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    return value


@app.exception_handler(RequestValidationError)
async def _validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Devuelve 422 con un detalle serializable (el payload puede traer inf/NaN)."""
    detail = _json_safe(jsonable_encoder(exc.errors()))
    return JSONResponse(status_code=422, content={"detail": detail})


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
    """Único cálculo del punto de reorden: ceil(demanda diaria × lead time) + stock de seguridad."""
    return math.ceil(float(p.avg_daily_demand) * float(p.lead_time_days)) + int(p.safety_stock)


def _needs_reorder(p: Params) -> bool:
    """Un producto debe reponerse si su existencia es menor o igual al punto de reorden."""
    return int(p.on_hand) <= _reorder_point(p)


def _review_demand(p: Params) -> int:
    """Demanda estimada durante el período de revisión."""
    return math.ceil(float(p.avg_daily_demand) * float(p.review_period_days))


def _products_to_reorder() -> list[Params]:
    """Productos activos que deben reponerse, ordenados por id ascendente."""
    return [
        p
        for _, p in sorted(_params.items())
        if p.active and _needs_reorder(p)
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
    p = _params_or_404(product_id)
    return Status(
        id=int(p.id),
        on_hand=int(p.on_hand),
        reorder_point=_reorder_point(p),
        needs_reorder=_needs_reorder(p),
    )


@app.get("/alerts", response_model=list[int])
def get_alerts() -> list[int]:
    """Lista los ids de los productos activos que deben reponerse."""
    return [int(p.id) for p in _products_to_reorder()]


@app.get("/suppliers/{supplier}/alerts", response_model=list[int])
def get_supplier_alerts(supplier: str) -> list[int]:
    """Lista los ids de los productos activos de un proveedor que deben reponerse."""
    return [
        int(p.id)
        for p in _products_to_reorder()
        if str(p.supplier).strip() == supplier
    ]


@app.get("/reports/reorder", response_model=list[ReorderLine])
def reorder_report() -> list[ReorderLine]:
    """Pedidos sugeridos para los productos activos que deben reponerse."""
    lines = []
    for p in _products_to_reorder():
        reorder_point = _reorder_point(p)
        available = int(p.on_hand)
        order_qty = reorder_point + _review_demand(p) - available
        lines.append(ReorderLine(id=int(p.id), supplier=str(p.supplier).strip(), on_hand=available,
                                 reorder_point=reorder_point, order_qty=order_qty))
    return lines
