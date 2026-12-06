"""P3 — Movimientos de inventario.

Registra entradas (IN) y salidas (OUT) de productos y mantiene el saldo de cada uno.
Almacenamiento en memoria.
"""
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="P3 - Movimientos de inventario")


class MovementIn(BaseModel):
    """Movimiento que envía el cliente."""

    product_id: int
    type: Literal["IN", "OUT"]
    quantity: int = Field(gt=0)


class Movement(MovementIn):
    """Movimiento registrado, con su identificador."""

    id: int


class Balance(BaseModel):
    """Saldo actual de un producto."""

    product_id: int
    balance: int


_movements: list[Movement] = []
_balances: dict[int, int] = {}
_next_id = 1


def reset_state() -> None:
    """Limpia los datos en memoria (la usa conftest.py)."""
    global _next_id
    _movements.clear()
    _balances.clear()
    _next_id = 1


def _signed_quantity(movement: MovementIn) -> int:
    """Cantidad con signo según el tipo de movimiento."""
    return movement.quantity if movement.type == "IN" else -movement.quantity


@app.post("/movements", status_code=201, response_model=Movement)
def create_movement(data: MovementIn) -> Movement:
    """Registra un movimiento y actualiza el saldo del producto."""
    global _next_id
    new_balance = _balances.get(data.product_id, 0) + _signed_quantity(data)
    if new_balance < 0:
        raise HTTPException(status_code=400, detail="insufficient_stock")
    movement = Movement(id=_next_id, **data.model_dump())
    _next_id += 1
    _movements.append(movement)
    _balances[data.product_id] = new_balance
    return movement


@app.get("/movements", response_model=list[Movement])
def list_movements() -> list[Movement]:
    """Lista todos los movimientos en orden de registro."""
    return list(_movements)


@app.get("/balance/{product_id}", response_model=Balance)
def get_balance(product_id: int) -> Balance:
    """Devuelve el saldo actual de un producto (0 si no tiene movimientos)."""
    return Balance(product_id=product_id, balance=_balances.get(product_id, 0))
