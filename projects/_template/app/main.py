"""Plantilla de servicio: FastAPI con almacenamiento en memoria."""
from fastapi import FastAPI

app = FastAPI(title="Px - nombre")

_items: dict[int, dict] = {}
_next_id = 1


def reset_state() -> None:
    """Limpia los datos en memoria (la usa conftest.py)."""
    global _next_id
    _items.clear()
    _next_id = 1
