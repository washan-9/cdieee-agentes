"""P4 — Reservas de stock.

Gestiona el stock de cada producto (disponible, reservado y consumido) y las reservas de
clientes: crear, consultar, confirmar y cancelar. Almacenamiento en memoria.
"""
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="P4 - Reservas de stock")

Status = Literal["active", "confirmed", "cancelled"]


class AvailableIn(BaseModel):
    """Stock disponible a fijar para un producto."""

    available: int = Field(ge=0)


class Stock(BaseModel):
    """Stock de un producto: disponible para reservar, reservado y ya consumido."""

    product_id: int
    available: int
    reserved: int = 0
    consumed: int = 0


class ReservationIn(BaseModel):
    """Reserva que solicita un cliente."""

    product_id: int
    quantity: int = Field(gt=0)
    customer: str = Field(min_length=1)


class Reservation(ReservationIn):
    """Reserva registrada, con su identificador y estado."""

    id: int
    status: Status = "active"


_stock: dict[int, Stock] = {}
_reservations: dict[int, Reservation] = {}
_next_id = 1


def reset_state() -> None:
    """Limpia los datos en memoria (la usa conftest.py)."""
    global _next_id
    _stock.clear()
    _reservations.clear()
    _next_id = 1


def _stock_or_404(product_id: int) -> Stock:
    """Devuelve el stock del producto o lanza 404 si no está registrado."""
    stock = _stock.get(product_id)
    if stock is None:
        raise HTTPException(status_code=404, detail="product_not_found")
    return stock


def _reservation_or_404(reservation_id: int) -> Reservation:
    """Devuelve la reserva o lanza 404 si no existe."""
    reservation = _reservations.get(reservation_id)
    if reservation is None:
        raise HTTPException(status_code=404, detail="reservation_not_found")
    return reservation


@app.put("/stock/{product_id}", response_model=Stock)
def set_stock(product_id: int, data: AvailableIn) -> Stock:
    """Fija el stock disponible de un producto (lo reservado y consumido no cambia)."""
    stock = _stock.get(product_id) or Stock(product_id=product_id, available=0)
    stock.available = data.available
    _stock[product_id] = stock
    return stock


@app.get("/stock", response_model=list[Stock])
def list_stock() -> list[Stock]:
    """Stock de todos los productos registrados, ordenado por producto."""
    return [_stock[pid] for pid in sorted(_stock)]


@app.get("/stock/{product_id}", response_model=Stock)
def get_stock(product_id: int) -> Stock:
    """Devuelve el stock de un producto."""
    return _stock_or_404(product_id)


@app.post("/reservations", status_code=201, response_model=Reservation)
def create_reservation(data: ReservationIn) -> Reservation:
    """Crea una reserva: mueve la cantidad de disponible a reservado."""
    global _next_id
    stock = _stock_or_404(data.product_id)
    if data.quantity > stock.available:
        raise HTTPException(status_code=409, detail="insufficient_stock")
    stock.available -= data.quantity
    stock.reserved += data.quantity
    reservation = Reservation(id=_next_id, **data.model_dump())
    _reservations[reservation.id] = reservation
    _next_id += 1
    return reservation


@app.get("/reservations", response_model=list[Reservation])
def list_reservations(
    customer: str | None = None,
    product_id: int | None = None,
    status: Status | None = None,
) -> list[Reservation]:
    """Lista las reservas en orden de creación, con filtros opcionales."""
    return [
        r for r in _reservations.values()
        if (customer is None or r.customer == customer)
        and (product_id is None or r.product_id == product_id)
        and (status is None or r.status == status)
    ]


@app.get("/reservations/{reservation_id}", response_model=Reservation)
def get_reservation(reservation_id: int) -> Reservation:
    """Obtiene una reserva por id."""
    return _reservation_or_404(reservation_id)


@app.post("/reservations/{reservation_id}/confirm", response_model=Reservation)
def confirm_reservation(reservation_id: int) -> Reservation:
    """Confirma la entrega: mueve la cantidad de reservado a consumido."""
    reservation = _reservation_or_404(reservation_id)
    if reservation.status == "cancelled":
        raise HTTPException(status_code=409, detail="reservation_cancelled")
    if reservation.status == "confirmed":
        raise HTTPException(status_code=409, detail="already_confirmed")
    stock = _stock_or_404(reservation.product_id)
    stock.reserved -= reservation.quantity
    stock.consumed += reservation.quantity
    reservation.status = "confirmed"
    return reservation


@app.delete("/reservations/{reservation_id}", response_model=Reservation)
def cancel_reservation(reservation_id: int, quantity: int | None = None) -> Reservation:
    """Cancela una reserva activa, total o parcialmente, liberando el stock reservado.

    Sin ``quantity`` libera toda la reserva (queda ``cancelled``). Con ``quantity`` libera
    solo esas unidades y reduce la cantidad reservada, salvo que coincida con la cantidad
    reservada, en cuyo caso equivale a una cancelación total.
    """
    reservation = _reservation_or_404(reservation_id)
    if reservation.status == "cancelled":
        raise HTTPException(status_code=409, detail="already_cancelled")
    if reservation.status == "confirmed":
        raise HTTPException(status_code=409, detail="already_confirmed")
    if quantity is not None and not 1 <= quantity <= reservation.quantity:
        raise HTTPException(status_code=422, detail="invalid_quantity")
    released = reservation.quantity if quantity is None else quantity
    stock = _stock_or_404(reservation.product_id)
    stock.reserved -= released
    stock.available += released
    if released == reservation.quantity:
        reservation.status = "cancelled"
    else:
        reservation.quantity -= released
    return reservation
