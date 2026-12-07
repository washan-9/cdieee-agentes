"""Pruebas de los criterios de aceptación: SKU normalizado/único y precio válido."""


def _payload(**kw):
    data = {"sku": "ABC-1", "name": "Tornillo", "price": 1.5, "category": "ferreteria"}
    data.update(kw)
    return data


def test_sku_normalizado(client):
    r = client.post("/products", json=_payload(sku="  ab-1 "))
    assert r.status_code == 201
    assert r.json()["sku"] == "AB-1"


def test_sku_vacio_422(client):
    assert client.post("/products", json=_payload(sku="   ")).status_code == 422
    assert client.post("/products", json=_payload(sku="")).status_code == 422


def test_duplicado_post(client):
    assert client.post("/products", json=_payload(sku="ab-1")).status_code == 201
    r = client.post("/products", json=_payload(sku=" AB-1 "))
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_sku"}


def test_duplicado_put_patch(client):
    a = client.post("/products", json=_payload(sku="A-1")).json()["id"]
    b = client.post("/products", json=_payload(sku="B-2")).json()["id"]
    r = client.put(f"/products/{b}", json=_payload(sku="a-1"))
    assert r.status_code == 409 and r.json() == {"detail": "duplicate_sku"}
    r = client.patch(f"/products/{b}", json={"sku": " a-1 "})
    assert r.status_code == 409 and r.json() == {"detail": "duplicate_sku"}
    assert client.get(f"/products/{b}").json()["sku"] == "B-2"
    assert client.get(f"/products/{a}").json()["sku"] == "A-1"


def test_propio_sku_permitido(client):
    pid = client.post("/products", json=_payload(sku="A-1")).json()["id"]
    r = client.put(f"/products/{pid}", json=_payload(sku=" a-1 "))
    assert r.status_code == 200 and r.json()["sku"] == "A-1"
    r = client.patch(f"/products/{pid}", json={"sku": "a-1"})
    assert r.status_code == 200 and r.json()["sku"] == "A-1"


def test_price_invalido(client):
    assert client.post("/products", json=_payload(price=0)).status_code == 422
    assert client.post("/products", json=_payload(price=-1)).status_code == 422
    pid = client.post("/products", json=_payload()).json()["id"]
    assert client.put(f"/products/{pid}", json=_payload(price=0)).status_code == 422
    assert client.patch(f"/products/{pid}", json={"price": 0}).status_code == 422
    assert client.get(f"/products/{pid}").json()["price"] == 1.5
    assert client.post("/products/bulk", json=[_payload(sku="X-1", price=0)]).status_code == 422


def test_bulk_todo_o_nada(client):
    r = client.post("/products/bulk", json=[_payload(sku="A-1"), _payload(sku="a-1 ")])
    assert r.status_code == 409 and r.json() == {"detail": "duplicate_sku"}
    assert client.get("/products").json() == []
    client.post("/products", json=_payload(sku="A-1"))
    r = client.post("/products/bulk", json=[_payload(sku="B-2"), _payload(sku="A-1")])
    assert r.status_code == 409
    assert [p["sku"] for p in client.get("/products").json()] == ["A-1"]
    r = client.post("/products/bulk", json=[_payload(sku="B-2"), _payload(sku="C-3", price=0)])
    assert r.status_code == 422
    assert [p["sku"] for p in client.get("/products").json()] == ["A-1"]


def test_sku_liberado_al_eliminar(client):
    pid = client.post("/products", json=_payload(sku="A-1")).json()["id"]
    assert client.delete(f"/products/{pid}").status_code == 204
    assert client.post("/products", json=_payload(sku="a-1")).status_code == 201
