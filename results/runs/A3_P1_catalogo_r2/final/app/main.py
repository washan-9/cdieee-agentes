"""P1 — Catálogo de productos.

Servicio REST del catálogo: alta, consulta con filtros, actualización total y parcial,
baja, carga masiva y resumen por categoría. Almacenamiento en memoria (sin base de datos).
"""
from fastapi import FastAPI, HTTPException, Query, Response
from pydantic import BaseModel, Field, field_validator, model_validator

app = FastAPI(title="P1 - Catálogo de productos")

# Campos de ProductPatch que no admiten un null explícito.
_NON_NULLABLE_PATCH_FIELDS = ("sku", "name", "price", "category")


def _normalize_sku(sku: str) -> str:
    """Normaliza un SKU: sin espacios en los extremos y en mayúsculas."""
    return sku.strip().upper()


class ProductIn(BaseModel):
    """Datos que envía el cliente al crear o reemplazar un producto."""

    sku: str
    name: str = Field(min_length=1)
    price: float = Field(gt=0)
    category: str = Field(min_length=1)
    active: bool = True
    tags: list[str] = []

    @field_validator("sku")
    @classmethod
    def _validate_sku(cls, value: str) -> str:
        """Normaliza el SKU y rechaza los que quedan vacíos."""
        normalized = _normalize_sku(value)
        if not normalized:
            raise ValueError("sku must not be empty")
        return normalized


class ProductPatch(BaseModel):
    """Actualización parcial: solo se modifican los campos enviados."""

    sku: str | None = None
    name: str | None = Field(default=None, min_length=1)
    price: float | None = Field(default=None, gt=0)
    category: str | None = Field(default=None, min_length=1)
    active: bool | None = None
    tags: list[str] | None = None

    @field_validator("sku")
    @classmethod
    def _validate_sku(cls, value: str | None) -> str | None:
        """Normaliza el SKU (si se envía) y rechaza los que quedan vacíos."""
        if value is None:
            return None
        normalized = _normalize_sku(value)
        if not normalized:
            raise ValueError("sku must not be empty")
        return normalized

    @model_validator(mode="after")
    def _reject_explicit_nulls(self) -> "ProductPatch":
        """Un campo obligatorio enviado como null no es un valor válido."""
        for field in _NON_NULLABLE_PATCH_FIELDS:
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field} must not be null")
        return self


class Product(ProductIn):
    """Producto almacenado, con su identificador."""

    id: int


class CategorySummary(BaseModel):
    """Cantidad de productos y precio promedio por categoría."""

    category: str
    count: int
    avg_price: float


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


def _ensure_unique_sku(sku: str, exclude_id: int | None = None) -> None:
    """Lanza 409 si otro producto ya usa el SKU (ya normalizado)."""
    for product_id, product in _products.items():
        if product_id == exclude_id:
            continue
        if product.sku == sku:
            raise HTTPException(status_code=409, detail="duplicate_sku")


def _store_new(data: ProductIn) -> Product:
    """Guarda un producto nuevo con id autoincremental."""
    global _next_id
    product = Product(id=_next_id, **data.model_dump())
    _products[product.id] = product
    _next_id += 1
    return product


def _matches(product: Product, category: str | None, q: str | None,
             min_price: float | None, max_price: float | None, only_active: bool) -> bool:
    """Indica si un producto cumple los filtros de búsqueda."""
    if only_active and not product.active:
        return False
    if category is not None and product.category.lower() != category.lower():
        return False
    if q is not None:
        text = q.lower()
        if text not in product.name.lower() and text not in product.sku.lower():
            return False
    if min_price is not None and product.price < min_price:
        return False
    if max_price is not None and product.price > max_price:
        return False
    return True


@app.post("/products", status_code=201, response_model=Product)
def create_product(data: ProductIn) -> Product:
    """Crea un producto nuevo."""
    _ensure_unique_sku(data.sku)
    return _store_new(data)


@app.post("/products/bulk", status_code=201, response_model=list[Product])
def create_products_bulk(items: list[ProductIn]) -> list[Product]:
    """Crea varios productos en una sola petición, en el orden recibido.

    Es todo o nada: si algún SKU se repite (contra el catálogo o dentro del lote)
    no se crea ninguno.
    """
    seen: set[str] = set()
    for item in items:
        if item.sku in seen:
            raise HTTPException(status_code=409, detail="duplicate_sku")
        _ensure_unique_sku(item.sku)
        seen.add(item.sku)
    return [_store_new(item) for item in items]


@app.get("/products", response_model=list[Product])
def list_products(
    category: str | None = None,
    q: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    only_active: bool = False,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> list[Product]:
    """Lista productos con filtros opcionales y paginación (orden por id)."""
    found = [p for p in _products.values()
             if _matches(p, category, q, min_price, max_price, only_active)]
    return found[offset:offset + limit]


@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int) -> Product:
    """Obtiene un producto por id."""
    return _get_or_404(product_id)


@app.put("/products/{product_id}", response_model=Product)
def replace_product(product_id: int, data: ProductIn) -> Product:
    """Reemplaza todos los datos de un producto existente."""
    _get_or_404(product_id)
    _ensure_unique_sku(data.sku, exclude_id=product_id)
    product = Product(id=product_id, **data.model_dump())
    _products[product_id] = product
    return product


@app.patch("/products/{product_id}", response_model=Product)
def update_product(product_id: int, data: ProductPatch) -> Product:
    """Modifica solo los campos enviados de un producto existente."""
    current = _get_or_404(product_id)
    changes = data.model_dump(exclude_unset=True)
    if "sku" in changes:
        _ensure_unique_sku(changes["sku"], exclude_id=product_id)
    product = current.model_copy(update=changes)
    _products[product_id] = product
    return product


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int) -> Response:
    """Elimina un producto."""
    _get_or_404(product_id)
    del _products[product_id]
    return Response(status_code=204)


@app.get("/categories", response_model=list[CategorySummary])
def list_categories() -> list[CategorySummary]:
    """Resumen por categoría (ordenado por nombre de categoría)."""
    groups: dict[str, list[float]] = {}
    for product in _products.values():
        groups.setdefault(product.category, []).append(product.price)
    return [
        CategorySummary(category=name, count=len(prices), avg_price=round(sum(prices) / len(prices), 2))
        for name, prices in sorted(groups.items())
    ]
