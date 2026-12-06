"""P5 — Auditoría de ajustes de inventario.

Registra los ajustes manuales de stock (quién, cuánto y por qué), su aprobación o rechazo
por un supervisor y un resumen neto por producto. Almacenamiento en memoria.
"""
from datetime import datetime
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="P5 - Auditoría de ajustes")

Status = Literal["pending", "approved", "rejected"]


class AdjustmentIn(BaseModel):
    """Ajuste que envía el cliente.

    `created_at` es opcional: si no se envía se usa la fecha y hora actual.
    Se permite enviarlo para cargar ajustes históricos.
    """

    product_id: int
    delta: int
    user: str = Field(min_length=1)
    reason: str
    created_at: datetime | None = None


class Adjustment(BaseModel):
    """Ajuste registrado."""

    id: int
    product_id: int
    delta: int
    user: str
    reason: str
    created_at: datetime
    status: Status = "pending"
    reviewed_by: str | None = None


class ReviewIn(BaseModel):
    """Supervisor que aprueba o rechaza un ajuste."""

    approver: str = Field(min_length=1)


class ProductSummary(BaseModel):
    """Resumen de ajustes aprobados de un producto."""

    product_id: int
    net_delta: int
    approved_count: int


_adjustments: dict[int, Adjustment] = {}
_next_id = 1


def reset_state() -> None:
    """Limpia los datos en memoria (la usa conftest.py)."""
    global _next_id
    _adjustments.clear()
    _next_id = 1


def _now() -> datetime:
    """Fecha y hora actual (sin zona horaria)."""
    return datetime.now()


def _adjustment_or_404(adjustment_id: int) -> Adjustment:
    """Devuelve el ajuste o lanza 404 si no existe."""
    adjustment = _adjustments.get(adjustment_id)
    if adjustment is None:
        raise HTTPException(status_code=404, detail="adjustment_not_found")
    return adjustment


def _review(adjustment_id: int, data: ReviewIn, new_status: Status) -> Adjustment:
    """Cambia el estado de un ajuste pendiente y registra quién lo revisó."""
    adjustment = _adjustment_or_404(adjustment_id)
    if adjustment.status != "pending":
        raise HTTPException(status_code=409, detail="already_reviewed")
    adjustment.status = new_status
    adjustment.reviewed_by = data.approver
    return adjustment


@app.post("/adjustments", status_code=201, response_model=Adjustment)
def create_adjustment(data: AdjustmentIn) -> Adjustment:
    """Registra un ajuste de inventario (queda pendiente de revisión)."""
    global _next_id
    adjustment = Adjustment(
        id=_next_id,
        product_id=data.product_id,
        delta=data.delta,
        user=data.user,
        reason=data.reason,
        created_at=data.created_at or _now(),
    )
    _adjustments[adjustment.id] = adjustment
    _next_id += 1
    return adjustment


@app.get("/adjustments", response_model=list[Adjustment])
def list_adjustments() -> list[Adjustment]:
    """Lista todos los ajustes registrados."""
    return list(_adjustments.values())


@app.get("/adjustments/summary", response_model=list[ProductSummary])
def adjustments_summary() -> list[ProductSummary]:
    """Delta neto y cantidad de ajustes aprobados por producto."""
    net: dict[int, list[int]] = {}
    for adj in _adjustments.values():
        if adj.status == "approved":
            net.setdefault(adj.product_id, []).append(adj.delta)
    return [ProductSummary(product_id=pid, net_delta=sum(d), approved_count=len(d))
            for pid, d in sorted(net.items())]


@app.get("/adjustments/{adjustment_id}", response_model=Adjustment)
def get_adjustment(adjustment_id: int) -> Adjustment:
    """Obtiene un ajuste por id."""
    return _adjustment_or_404(adjustment_id)


@app.post("/adjustments/{adjustment_id}/approve", response_model=Adjustment)
def approve_adjustment(adjustment_id: int, data: ReviewIn) -> Adjustment:
    """Aprueba un ajuste pendiente."""
    return _review(adjustment_id, data, "approved")


@app.post("/adjustments/{adjustment_id}/reject", response_model=Adjustment)
def reject_adjustment(adjustment_id: int, data: ReviewIn) -> Adjustment:
    """Rechaza un ajuste pendiente."""
    return _review(adjustment_id, data, "rejected")
