"""Pruebas de las reglas de SKU (normalización/unicidad) y precio (P1)."""


def _payload(**kw):
    data = {"sku": "ABC-1", "name": "Tornillo", "price": 1.5, "category": "ferreteria"}
    data.update(kw)
    return data


def test_sku_se_guarda_normalizado(client):
    r = client.post("/products", json=_payload(sku="  ab-1 "))
    assert r.status_code == 201
    assert r.json()["sku"] == "AB-1"


def test_sku_vacio_tras_trim_es_422(client):
    assert client.post("/products", json=_payload(sku="   ")).status_code == 422


def test_sku_duplicado_en_alta(client):
    client.post("/products", json=_payload(sku="A-1"))
    r = client.post("/products", json=_payload(sku=" a-1 "))
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_sku"}


def test_sku_duplicado_en_put_y_patch(client):
    client.post("/products", json=_payload(sku="A-1"))
    pid = client.post("/products", json=_payload(sku="B-2")).json()["id"]
    assert client.put(f"/products/{pid}", json=_payload(sku="a-1")).status_code == 409
    assert client.patch(f"/products/{pid}", json={"sku": "a-1"}).status_code == 409


def test_conservar_el_propio_sku_esta_permitido(client):
    pid = client.post("/products", json=_payload(sku="A-1")).json()["id"]
    assert client.patch(f"/products/{pid}", json={"sku": " a-1 "}).status_code == 200
    assert client.put(f"/products/{pid}", json=_payload(sku="a-1")).status_code == 200


def test_precio_debe_ser_mayor_que_cero(client):
    assert client.post("/products", json=_payload(price=0)).status_code == 422
    assert client.post("/products", json=_payload(price=-1)).status_code == 422
    pid = client.post("/products", json=_payload()).json()["id"]
    assert client.put(f"/products/{pid}", json=_payload(price=0)).status_code == 422
    assert client.patch(f"/products/{pid}", json={"price": 0}).status_code == 422
    assert client.get(f"/products/{pid}").json()["price"] == 1.5


def test_patch_no_acepta_sku_ni_price_nulos(client):
    pid = client.post("/products", json=_payload()).json()["id"]
    assert client.patch(f"/products/{pid}", json={"sku": None}).status_code == 422
    assert client.patch(f"/products/{pid}", json={"price": None}).status_code == 422
    assert client.patch(f"/products/{pid}", json={"sku": "   "}).status_code == 422
    assert client.patch(f"/products/{pid}", json={"name": "Tuerca"}).status_code == 200


def test_bulk_es_todo_o_nada(client):
    assert client.post("/products/bulk", json=[_payload(sku="A-1"), _payload(sku="a-1")]).status_code == 409
    assert client.post("/products/bulk", json=[_payload(sku="A-1"), _payload(sku="B-2", price=0)]).status_code == 422
    assert client.get("/products").json() == []


def test_bulk_contra_catalogo_existente(client):
    client.post("/products", json=_payload(sku="A-1"))
    assert client.post("/products/bulk", json=[_payload(sku="B-2"), _payload(sku="a-1")]).status_code == 409
    assert len(client.get("/products").json()) == 1


def test_sku_queda_libre_al_eliminar(client):
    pid = client.post("/products", json=_payload(sku="A-1")).json()["id"]
    assert client.delete(f"/products/{pid}").status_code == 204
    assert client.post("/products", json=_payload(sku="a-1")).status_code == 201
