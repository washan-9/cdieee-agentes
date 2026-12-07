"""Pruebas de las reglas de SKU y precio (normalización, unicidad, atomicidad)."""


def _p(**kw):
    data = {"sku": "ABC-1", "name": "Tornillo", "price": 1.5, "category": "ferreteria"}
    data.update(kw)
    return data


def test_sku_normalizado(client):
    r = client.post("/products", json=_p(sku="  ab-1 "))
    assert r.status_code == 201
    assert r.json()["sku"] == "AB-1"
    assert client.post("/products", json=_p(sku="   ")).status_code == 422


def test_sku_duplicado(client):
    client.post("/products", json=_p(sku="A-1"))
    r = client.post("/products", json=_p(sku=" a-1 "))
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_sku"}
    pid = client.post("/products", json=_p(sku="B-2")).json()["id"]
    assert client.put(f"/products/{pid}", json=_p(sku="A-1")).status_code == 409
    assert client.patch(f"/products/{pid}", json={"sku": "a-1"}).status_code == 409
    # Conservar el propio SKU (con otro formato) está permitido.
    assert client.patch(f"/products/{pid}", json={"sku": " b-2 "}).status_code == 200
    assert client.put(f"/products/{pid}", json=_p(sku="b-2")).status_code == 200


def test_precio_invalido(client):
    assert client.post("/products", json=_p(price=0)).status_code == 422
    assert client.post("/products", json=_p(price=-1)).status_code == 422
    pid = client.post("/products", json=_p()).json()["id"]
    assert client.put(f"/products/{pid}", json=_p(price=0)).status_code == 422
    assert client.patch(f"/products/{pid}", json={"price": 0}).status_code == 422
    assert client.get(f"/products/{pid}").json()["price"] == 1.5


def test_bulk_atomico(client):
    client.post("/products", json=_p(sku="A-1"))
    assert client.post("/products/bulk", json=[_p(sku="B-2"), _p(sku="A-1")]).status_code == 409
    assert len(client.get("/products").json()) == 1
    assert client.post("/products/bulk", json=[_p(sku="C-3"), _p(sku=" c-3 ")]).status_code == 409
    assert len(client.get("/products").json()) == 1
    assert client.post("/products/bulk", json=[_p(sku="D-4"), _p(sku="E-5", price=0)]).status_code == 422
    assert len(client.get("/products").json()) == 1


def test_eliminar_libera_sku(client):
    pid = client.post("/products", json=_p(sku="A-1")).json()["id"]
    client.delete(f"/products/{pid}")
    assert client.post("/products", json=_p(sku="a-1")).status_code == 201
