"""P5 — Auditoría de ajustes de inventario.

Registra los ajustes manuales de stock (quién, cuánto y por qué) para auditoría.
Almacenamiento en memoria.
"""
from datetime import datetime

from fastapi import FastAPI
from pydantic import BaseModel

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


@app.get("/adjustments", response_model=list[Adjustment])
def list_adjustments() -> list[Adjustment]:
    """Lista todos los ajustes registrados."""
    return list(_adjustments)
