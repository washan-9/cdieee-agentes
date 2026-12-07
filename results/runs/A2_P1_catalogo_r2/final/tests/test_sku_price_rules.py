"""Pruebas de las reglas de SKU y precio (normalización, unicidad, atomicidad)."""


def _p(**kw):
    d = {"sku": "ABC-1", "name": "Tornillo", "price": 1.5, "category": "ferreteria"}
    d.update(kw)
    return d


def test_normalizacion_sku(client):
    r = client.post("/products", json=_p(sku="  ab-1 "))
    assert r.status_code == 201
    assert r.json()["sku"] == "AB-1"
    assert client.post("/products", json=_p(sku="   ")).status_code == 422


def test_sku_duplicado(client):
    assert client.post("/products", json=_p(sku="A-1")).status_code == 201
    r = client.post("/products", json=_p(sku=" a-1 "))
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_sku"}
    pid = client.post("/products", json=_p(sku="B-2")).json()["id"]
    assert client.put(f"/products/{pid}", json=_p(sku="A-1")).status_code == 409
    assert client.patch(f"/products/{pid}", json={"sku": "a-1"}).status_code == 409
    # conservar el propio SKU (aunque cambien espacios/mayúsculas) está permitido
    assert client.put(f"/products/{pid}", json=_p(sku=" b-2 ")).status_code == 200
    assert client.patch(f"/products/{pid}", json={"sku": "B-2"}).status_code == 200


def test_precio_mayor_que_cero(client):
    assert client.post("/products", json=_p(price=0)).status_code == 422
    assert client.post("/products", json=_p(price=-1)).status_code == 422
    pid = client.post("/products", json=_p()).json()["id"]
    assert client.put(f"/products/{pid}", json=_p(price=0)).status_code == 422
    assert client.patch(f"/products/{pid}", json={"price": 0}).status_code == 422
    assert client.get(f"/products/{pid}").json()["price"] == 1.5


def test_patch_nulos_e_invalidos(client):
    pid = client.post("/products", json=_p()).json()["id"]
    assert client.patch(f"/products/{pid}", json={"sku": None}).status_code == 422
    assert client.patch(f"/products/{pid}", json={"price": None}).status_code == 422
    assert client.patch(f"/products/{pid}", json={"sku": "  "}).status_code == 422
    product = client.get(f"/products/{pid}").json()
    assert product["sku"] == "ABC-1" and product["price"] == 1.5


def test_bulk_todo_o_nada(client):
    assert client.post("/products/bulk", json=[_p(sku="A-1"), _p(sku="a-1 ")]).status_code == 409
    assert client.get("/products").json() == []
    assert client.post("/products/bulk", json=[_p(sku="A-1"), _p(sku="B-2", price=0)]).status_code == 422
    assert client.get("/products").json() == []
    client.post("/products", json=_p(sku="C-3"))
    assert client.post("/products/bulk", json=[_p(sku="D-4"), _p(sku="c-3")]).status_code == 409
    assert [p["sku"] for p in client.get("/products").json()] == ["C-3"]


def test_sku_libre_tras_eliminar(client):
    pid = client.post("/products", json=_p(sku="A-1")).json()["id"]
    client.delete(f"/products/{pid}")
    assert client.post("/products", json=_p(sku="a-1")).status_code == 201
