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

MIN_REASON_LENGTH = 5
DEFAULT_LIMIT = 50
MAX_LIMIT = 100


class AdjustmentIn(BaseModel):
    """Ajuste que envía el cliente.

    `created_at` es opcional: si no se envía se usa la fecha y hora actual.
    Se permite enviarlo para cargar ajustes históricos.

    `reason` es obligatorio y, sin contar los espacios de los extremos, debe tener al
    menos 5 caracteres; se guarda sin esos espacios. `delta` no puede ser 0.
    """

    product_id: int
    delta: int
    user: str = Field(min_length=1)
    reason: str = Field(min_length=MIN_REASON_LENGTH)
    created_at: datetime | None = None

    @field_validator("reason", mode="before")
    @classmethod
    def _strip_reason(cls, value: object) -> object:
        """Quita los espacios de los extremos antes de validar la longitud."""
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator("delta")
    @classmethod
    def _delta_not_zero(cls, value: int) -> int:
        """Un ajuste de 0 no tiene sentido: se rechaza."""
        if value == 0:
            raise ValueError("delta_must_not_be_zero")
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


def _naive(dt: datetime) -> datetime:
    """Normaliza a fecha/hora sin zona (UTC) para poder comparar y ordenar."""
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def _sort_key(adjustment: Adjustment) -> tuple[datetime, int]:
    """Orden por `created_at` descendente y, a igual fecha, por `id` descendente."""
    return (_naive(adjustment.created_at), adjustment.id)


def _matches(
    adjustment: Adjustment,
    user: str | None,
    product_id: int | None,
    status: Status | None,
    date_from: date | None,
    date_to: date | None,
) -> bool:
    """Indica si el ajuste cumple todos los filtros indicados."""
    if user is not None and adjustment.user != user:
        return False
    if product_id is not None and adjustment.product_id != product_id:
        return False
    if status is not None and adjustment.status != status:
        return False
    day = _naive(adjustment.created_at).date()
    if date_from is not None and day < date_from:
        return False
    if date_to is not None and day > date_to:
        return False
    return True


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
    limit: int = Query(DEFAULT_LIMIT, ge=1, le=MAX_LIMIT),
    offset: int = Query(0, ge=0),
) -> list[Adjustment]:
    """Lista los ajustes registrados, con filtros combinables, orden y paginación."""
    if date_from is not None and date_to is not None and date_from > date_to:
        raise HTTPException(status_code=422, detail="invalid_date_range")

    selected = [
        adj for adj in _adjustments.values()
        if _matches(adj, user, product_id, status, date_from, date_to)
    ]
    selected.sort(key=_sort_key, reverse=True)
    return selected[offset:offset + limit]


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
