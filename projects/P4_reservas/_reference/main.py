"""P4 — Reservas de stock.

Gestiona el stock disponible de cada producto y las reservas que lo descuentan.
Almacenamiento en memoria.
"""
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="P4 - Reservas de stock")


class AvailableIn(BaseModel):
    """Stock disponible a fijar para un producto."""

    available: int = Field(ge=0)


class Stock(BaseModel):
    """Stock disponible de un producto."""

    product_id: int
    available: int


class ReservationIn(BaseModel):
    """Reserva que solicita el cliente."""

    product_id: int
    quantity: int = Field(gt=0)


class Reservation(ReservationIn):
    """Reserva registrada, con su identificador y estado."""

    id: int
    status: Literal["active", "cancelled"] = "active"


_stock: dict[int, int] = {}
_reservations: dict[int, Reservation] = {}
_next_id = 1


def reset_state() -> None:
    """Limpia los datos en memoria (la usa conftest.py)."""
    global _next_id
    _stock.clear()
    _reservations.clear()
    _next_id = 1


def _get_reservation_or_404(reservation_id: int) -> Reservation:
    """Devuelve la reserva o lanza 404 si no existe."""
    reservation = _reservations.get(reservation_id)
    if reservation is None:
        raise HTTPException(status_code=404, detail="reservation_not_found")
    return reservation


@app.put("/stock/{product_id}", response_model=Stock)
def set_stock(product_id: int, data: AvailableIn) -> Stock:
    """Fija el stock disponible de un producto."""
    _stock[product_id] = data.available
    return Stock(product_id=product_id, available=data.available)


@app.get("/stock/{product_id}", response_model=Stock)
def get_stock(product_id: int) -> Stock:
    """Devuelve el stock disponible de un producto."""
    if product_id not in _stock:
        raise HTTPException(status_code=404, detail="product_not_found")
    return Stock(product_id=product_id, available=_stock[product_id])


@app.post("/reservations", status_code=201, response_model=Reservation)
def create_reservation(data: ReservationIn) -> Reservation:
    """Crea una reserva y descuenta la cantidad del stock disponible."""
    global _next_id
    available = _stock.get(data.product_id, 0)
    if data.quantity > available:
        raise HTTPException(status_code=409, detail="insufficient_stock")
    _stock[data.product_id] = available - data.quantity
    reservation = Reservation(id=_next_id, **data.model_dump())
    _reservations[reservation.id] = reservation
    _next_id += 1
    return reservation


@app.get("/reservations/{reservation_id}", response_model=Reservation)
def get_reservation(reservation_id: int) -> Reservation:
    """Obtiene una reserva por id."""
    return _get_reservation_or_404(reservation_id)


@app.delete("/reservations/{reservation_id}", response_model=Reservation)
def cancel_reservation(reservation_id: int) -> Reservation:
    """Cancela una reserva activa y devuelve su cantidad al stock disponible."""
    reservation = _get_reservation_or_404(reservation_id)
    if reservation.status == "cancelled":
        raise HTTPException(status_code=409, detail="already_cancelled")
    reservation.status = "cancelled"
    pid = reservation.product_id
    _stock[pid] = _stock.get(pid, 0) + reservation.quantity
    return reservation
