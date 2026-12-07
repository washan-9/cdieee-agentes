"""Pruebas de las reglas de SKU normalizado/único y de precio positivo."""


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
    pid = client.post("/products", json=_p(sku="A-1")).json()["id"]
    r = client.post("/products", json=_p(sku=" a-1 "))
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_sku"}
    pid2 = client.post("/products", json=_p(sku="B-2")).json()["id"]
    assert client.put(f"/products/{pid2}", json=_p(sku="A-1")).status_code == 409
    assert client.patch(f"/products/{pid2}", json={"sku": "a-1"}).status_code == 409
    # conservar el propio SKU (con otros espacios/mayúsculas) está permitido
    assert client.put(f"/products/{pid}", json=_p(sku=" a-1 ")).status_code == 200
    assert client.patch(f"/products/{pid}", json={"sku": " A-1 "}).status_code == 200
    assert client.patch(f"/products/{pid}", json={"sku": "  "}).status_code == 422
    assert client.patch(f"/products/{pid}", json={"sku": None}).status_code == 422


def test_precio_positivo(client):
    assert client.post("/products", json=_p(price=0)).status_code == 422
    assert client.post("/products", json=_p(price=-1)).status_code == 422
    pid = client.post("/products", json=_p()).json()["id"]
    assert client.put(f"/products/{pid}", json=_p(price=0)).status_code == 422
    assert client.patch(f"/products/{pid}", json={"price": 0}).status_code == 422
    assert client.patch(f"/products/{pid}", json={"price": None}).status_code == 422
    assert client.get(f"/products/{pid}").json()["price"] == 1.5


def test_bulk_todo_o_nada(client):
    client.post("/products", json=_p(sku="X-1"))
    assert client.post("/products/bulk", json=[_p(sku="N-1"), _p(sku="X-1")]).status_code == 409
    assert client.post("/products/bulk", json=[_p(sku="N-1"), _p(sku=" n-1 ")]).status_code == 409
    assert client.post("/products/bulk", json=[_p(sku="N-1"), _p(sku="N-2", price=0)]).status_code == 422
    assert [p["sku"] for p in client.get("/products").json()] == ["X-1"]


def test_sku_libre_tras_eliminar(client):
    pid = client.post("/products", json=_p(sku="Z-1")).json()["id"]
    assert client.delete(f"/products/{pid}").status_code == 204
    assert client.post("/products", json=_p(sku="z-1")).status_code == 201
