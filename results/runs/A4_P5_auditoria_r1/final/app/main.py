"""P5 — Auditoría de ajustes de inventario.

Registra los ajustes manuales de stock (quién, cuánto y por qué), su aprobación o rechazo
por un supervisor y un resumen neto por producto. Almacenamiento en memoria.
"""
from datetime import date, datetime, timezone
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

app = FastAPI(title="P5 - Auditoría de ajustes")

Status = Literal["pending", "approved", "rejected"]

REASON_MIN_LENGTH = 5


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

    @field_validator("reason")
    @classmethod
    def _validate_reason(cls, value: str) -> str:
        """El motivo es obligatorio, se guarda sin espacios y exige un mínimo de caracteres."""
        cleaned = value.strip()
        if len(cleaned) < REASON_MIN_LENGTH:
            raise ValueError(f"reason must have at least {REASON_MIN_LENGTH} characters")
        return cleaned

    @field_validator("delta")
    @classmethod
    def _validate_delta(cls, value: int) -> int:
        """Un ajuste de 0 no tiene sentido."""
        if value == 0:
            raise ValueError("delta must not be 0")
        return value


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
    if data.approver == adjustment.user:
        raise HTTPException(status_code=403, detail="self_approval_forbidden")
    if adjustment.status != "pending":
        raise HTTPException(status_code=409, detail="already_reviewed")
    adjustment.status = new_status
    adjustment.reviewed_by = data.approver
    return adjustment


def _sort_key(adjustment: Adjustment) -> tuple[datetime, int]:
    """Clave de orden: fecha (normalizada a naive) y, a igualdad, el id."""
    created_at = adjustment.created_at
    if created_at.tzinfo is not None:
        created_at = created_at.astimezone(timezone.utc).replace(tzinfo=None)
    return (created_at, adjustment.id)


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
def list_adjustments(
    user: str | None = None,
    product_id: int | None = None,
    status: Status | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> list[Adjustment]:
    """Lista los ajustes, con filtros combinables, orden descendente y paginación."""
    if date_from is not None and date_to is not None and date_from > date_to:
        raise HTTPException(status_code=422, detail="invalid_date_range")

    items = list(_adjustments.values())
    if user is not None:
        items = [adj for adj in items if adj.user == user]
    if product_id is not None:
        items = [adj for adj in items if adj.product_id == product_id]
    if status is not None:
        items = [adj for adj in items if adj.status == status]
    if date_from is not None:
        items = [adj for adj in items if adj.created_at.date() >= date_from]
    if date_to is not None:
        items = [adj for adj in items if adj.created_at.date() <= date_to]

    items.sort(key=_sort_key, reverse=True)
    return items[offset:offset + limit]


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
