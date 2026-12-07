"""Regresión de las reglas de SKU (normalización/unicidad) y precio > 0."""


def _payload(**kw):
    data = {"sku": "ABC-1", "name": "Tornillo", "price": 1.5, "category": "ferreteria"}
    data.update(kw)
    return data


def test_sku_normalizado_y_vacio(client):
    r = client.post("/products", json=_payload(sku="  ab-1 "))
    assert r.status_code == 201
    assert r.json()["sku"] == "AB-1"
    assert client.post("/products", json=_payload(sku="   ")).status_code == 422


def test_sku_duplicado_en_alta(client):
    client.post("/products", json=_payload(sku="AB-1"))
    r = client.post("/products", json=_payload(sku=" ab-1 "))
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_sku"}


def test_sku_duplicado_en_put_y_patch(client):
    pid = client.post("/products", json=_payload(sku="AB-1")).json()["id"]
    other = client.post("/products", json=_payload(sku="B-2")).json()["id"]
    assert client.put(f"/products/{pid}", json=_payload(sku=" ab-1 ")).status_code == 200
    assert client.put(f"/products/{other}", json=_payload(sku="AB-1")).status_code == 409
    assert client.patch(f"/products/{pid}", json={"sku": "Ab-1 "}).status_code == 200
    assert client.patch(f"/products/{other}", json={"sku": "ab-1"}).status_code == 409


def test_precio_invalido(client):
    assert client.post("/products", json=_payload(sku="X-1", price=0)).status_code == 422
    assert client.post("/products", json=_payload(sku="X-1", price=-2)).status_code == 422
    pid = client.post("/products", json=_payload(sku="X-1")).json()["id"]
    assert client.put(f"/products/{pid}", json=_payload(sku="X-1", price=0)).status_code == 422
    assert client.patch(f"/products/{pid}", json={"price": 0}).status_code == 422
    assert client.patch(f"/products/{pid}", json={"price": None}).status_code == 422
    assert client.get(f"/products/{pid}").json()["price"] == 1.5


def test_bulk_todo_o_nada(client):
    client.post("/products", json=_payload(sku="AB-1"))
    before = len(client.get("/products").json())
    assert client.post("/products/bulk", json=[_payload(sku="N-1"), _payload(sku=" n-1 ")]).status_code == 409
    assert client.post("/products/bulk", json=[_payload(sku="N-2"), _payload(sku="AB-1")]).status_code == 409
    assert client.post("/products/bulk", json=[_payload(sku="N-3"), _payload(sku="N-4", price=0)]).status_code == 422
    assert len(client.get("/products").json()) == before


def test_sku_liberado_al_eliminar(client):
    pid = client.post("/products", json=_payload(sku="AB-1")).json()["id"]
    assert client.delete(f"/products/{pid}").status_code == 204
    assert client.post("/products", json=_payload(sku="ab-1")).status_code == 201
