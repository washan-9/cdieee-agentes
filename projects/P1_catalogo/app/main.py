"""P1 — Catálogo de productos.

Servicio REST con CRUD de productos. Almacenamiento en memoria (sin base de datos).
"""
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel

app = FastAPI(title="P1 - Catálogo de productos")


class ProductIn(BaseModel):
    """Datos que envía el cliente al crear o actualizar un producto."""

    sku: str
    name: str
    price: float
    category: str


class Product(ProductIn):
    """Producto almacenado, con su identificador."""

    id: int


_products: dict[int, Product] = {}
_next_id = 1


def reset_state() -> None:
    """Limpia los datos en memoria (la usa conftest.py)."""
    global _next_id
    _products.clear()
    _next_id = 1


def _get_or_404(product_id: int) -> Product:
    """Devuelve el producto o lanza 404 si no existe."""
    product = _products.get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="product_not_found")
    return product


@app.post("/products", status_code=201, response_model=Product)
def create_product(data: ProductIn) -> Product:
    """Crea un producto nuevo y le asigna un id autoincremental."""
    global _next_id
    product = Product(id=_next_id, **data.model_dump())
    _products[product.id] = product
    _next_id += 1
    return product


@app.get("/products", response_model=list[Product])
def list_products() -> list[Product]:
    """Lista todos los productos en orden de creación."""
    return list(_products.values())


@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int) -> Product:
    """Obtiene un producto por id."""
    return _get_or_404(product_id)


@app.put("/products/{product_id}", response_model=Product)
def update_product(product_id: int, data: ProductIn) -> Product:
    """Reemplaza los datos de un producto existente."""
    _get_or_404(product_id)
    product = Product(id=product_id, **data.model_dump())
    _products[product_id] = product
    return product


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int) -> Response:
    """Elimina un producto."""
    _get_or_404(product_id)
    del _products[product_id]
    return Response(status_code=204)
