"""P5 — Auditoría de ajustes de inventario.

Registra los ajustes manuales de stock (quién, cuánto y por qué) para auditoría.
Almacenamiento en memoria.
"""
from datetime import date, datetime

from fastapi import FastAPI
from pydantic import BaseModel, field_validator

app = FastAPI(title="P5 - Auditoría de ajustes")


class AdjustmentIn(BaseModel):
    """Ajuste que envía el cliente.

    `created_at` es opcional: si no se envía se usa la fecha y hora actual.
    Se permite enviarlo para cargar ajustes históricos.
    """

    product_id: int
    delta: int
    user: str
    reason: str
    created_at: datetime | None = None

    @field_validator("reason")
    @classmethod
    def validate_reason(cls, value: str) -> str:
        """El motivo es obligatorio: mínimo 5 caracteres sin contar espacios laterales."""
        value = value.strip()
        if len(value) < 5:
            raise ValueError("reason debe tener al menos 5 caracteres")
        return value


class Adjustment(BaseModel):
    """Ajuste registrado."""

    id: int
    product_id: int
    delta: int
    user: str
    reason: str
    created_at: datetime


_adjustments: list[Adjustment] = []
_next_id = 1


def reset_state() -> None:
    """Limpia los datos en memoria (la usa conftest.py)."""
    global _next_id
    _adjustments.clear()
    _next_id = 1


def _now() -> datetime:
    """Fecha y hora actual (sin zona horaria)."""
    return datetime.now()


@app.post("/adjustments", status_code=201, response_model=Adjustment)
def create_adjustment(data: AdjustmentIn) -> Adjustment:
    """Registra un ajuste de inventario."""
    global _next_id
    adjustment = Adjustment(
        id=_next_id,
        product_id=data.product_id,
        delta=data.delta,
        user=data.user,
        reason=data.reason,
        created_at=data.created_at or _now(),
    )
    _adjustments.append(adjustment)
    _next_id += 1
    return adjustment


def _matches(
    adj: Adjustment,
    user: str | None,
    product_id: int | None,
    date_from: date | None,
    date_to: date | None,
) -> bool:
    """Indica si un ajuste cumple todos los filtros indicados."""
    day = adj.created_at.date()
    return (
        (user is None or adj.user == user)
        and (product_id is None or adj.product_id == product_id)
        and (date_from is None or day >= date_from)
        and (date_to is None or day <= date_to)
    )


@app.get("/adjustments", response_model=list[Adjustment])
def list_adjustments(
    user: str | None = None,
    product_id: int | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[Adjustment]:
    """Lista los ajustes filtrados, del más reciente al más antiguo."""
    found = [a for a in _adjustments if _matches(a, user, product_id, date_from, date_to)]
    return sorted(found, key=lambda a: (a.created_at, a.id), reverse=True)
