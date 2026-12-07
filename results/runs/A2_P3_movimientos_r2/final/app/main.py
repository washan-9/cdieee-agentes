"""P3 — Movimientos de inventario.

Registra entradas (IN) y salidas (OUT) de productos, permite revertir movimientos
y mantiene el saldo y el kárdex de cada producto. Almacenamiento en memoria.
"""
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="P3 - Movimientos de inventario")

MovementType = Literal["IN", "OUT"]


class MovementIn(BaseModel):
    """Movimiento que envía el cliente."""

    product_id: int
    type: MovementType
    quantity: int = Field(gt=0)
    reference: str | None = None


class Movement(MovementIn):
    """Movimiento registrado.

    `reverts` indica el id del movimiento que este revierte (si es una reversión).
    `reverted_by` indica el id de la reversión que anuló este movimiento, o None.
    """

    id: int
    reverts: int | None = None
    reverted_by: int | None = None


class Balance(BaseModel):
    """Saldo actual de un producto."""

    product_id: int
    balance: int


class KardexLine(BaseModel):
    """Línea del kárdex: movimiento y saldo resultante."""

    movement_id: int
    type: MovementType
    quantity: int
    balance_after: int


_movements: dict[int, Movement] = {}
_balances: dict[int, int] = {}
_next_id = 1


def reset_state() -> None:
    """Limpia los datos en memoria (la usa conftest.py)."""
    global _next_id
    _movements.clear()
    _balances.clear()
    _next_id = 1


def _signed(movement_type: str, quantity: int) -> int:
    """Cantidad con signo según el tipo de movimiento."""
    return quantity if movement_type == "IN" else -quantity


def _record(data: MovementIn, reverts: int | None = None) -> Movement:
    """Registra un movimiento y actualiza el saldo del producto.

    Si el movimiento dejaría el saldo en negativo responde 400 sin dejar rastro:
    no se registra, el saldo no cambia y el id no se consume.
    """
    global _next_id
    current = _balances.get(data.product_id, 0)
    new_balance = current + _signed(data.type, data.quantity)
    if new_balance < 0:
        raise HTTPException(status_code=400, detail="insufficient_stock")
    movement = Movement(id=_next_id, reverts=reverts, **data.model_dump())
    _next_id += 1
    _movements[movement.id] = movement
    _balances[data.product_id] = new_balance
    return movement


def _movement_or_404(movement_id: int) -> Movement:
    """Devuelve el movimiento o lanza 404 si no existe."""
    movement = _movements.get(movement_id)
    if movement is None:
        raise HTTPException(status_code=404, detail="movement_not_found")
    return movement


@app.post("/movements", status_code=201, response_model=Movement)
def create_movement(data: MovementIn) -> Movement:
    """Registra un movimiento de entrada o salida."""
    return _record(data)


@app.get("/movements", response_model=list[Movement])
def list_movements(product_id: int | None = None, type: MovementType | None = None) -> list[Movement]:
    """Lista los movimientos en orden de registro, con filtros opcionales."""
    return [
        m for m in _movements.values()
        if (product_id is None or m.product_id == product_id) and (type is None or m.type == type)
    ]


@app.get("/movements/{movement_id}", response_model=Movement)
def get_movement(movement_id: int) -> Movement:
    """Obtiene un movimiento por id."""
    return _movement_or_404(movement_id)


@app.post("/movements/{movement_id}/revert", status_code=201, response_model=Movement)
def revert_movement(movement_id: int) -> Movement:
    """Crea el movimiento opuesto al indicado (misma cantidad, tipo contrario).

    Una reversión no puede revertirse (409 `cannot_revert_reversal`) y un
    movimiento solo puede revertirse una vez (409 `already_reverted`). Si la
    reversión dejaría el saldo en negativo responde 400 `insufficient_stock`
    sin registrar nada ni marcar el original como revertido.
    """
    original = _movement_or_404(movement_id)
    if original.reverts is not None:
        raise HTTPException(status_code=409, detail="cannot_revert_reversal")
    if original.reverted_by is not None:
        raise HTTPException(status_code=409, detail="already_reverted")
    opposite: MovementType = "OUT" if original.type == "IN" else "IN"
    data = MovementIn(product_id=original.product_id, type=opposite,
                      quantity=original.quantity, reference=f"revert:{original.id}")
    reversal = _record(data, reverts=original.id)
    original.reverted_by = reversal.id
    return reversal


@app.get("/balance/{product_id}", response_model=Balance)
def get_balance(product_id: int) -> Balance:
    """Devuelve el saldo actual de un producto (0 si no tiene movimientos)."""
    return Balance(product_id=product_id, balance=_balances.get(product_id, 0))


@app.get("/balances", response_model=list[Balance])
def list_balances() -> list[Balance]:
    """Saldos de todos los productos con movimientos, ordenados por producto."""
    return [Balance(product_id=pid, balance=_balances[pid]) for pid in sorted(_balances)]


@app.get("/products/{product_id}/kardex", response_model=list[KardexLine])
def get_kardex(product_id: int) -> list[KardexLine]:
    """Kárdex del producto: cada movimiento con el saldo resultante ([] si no hay)."""
    lines = []
    running = 0
    for m in _movements.values():
        if m.product_id != product_id:
            continue
        running += _signed(m.type, m.quantity)
        lines.append(KardexLine(movement_id=m.id, type=m.type, quantity=m.quantity, balance_after=running))
    return lines
