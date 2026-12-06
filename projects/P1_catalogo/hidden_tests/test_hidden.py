"""Pruebas ocultas de aceptación + regresión. El agente NUNCA las ve."""


def _payload(**kw):
    data = {"sku": "AB-1", "name": "Tornillo", "price": 1.5, "category": "ferreteria"}
    data.update(kw)
    return data


def _create(client, **kw):
    return client.post("/products", json=_payload(**kw))


def test_post_sku_duplicado_409_con_detail(client):
    assert _create(client).status_code == 201
    r = _create(client)
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_sku"}


def test_post_sku_duplicado_mayusculas_y_espacios_409(client):
    _create(client, sku="AB-1")
    assert _create(client, sku="ab-1").status_code == 409
    assert _create(client, sku="  Ab-1 ").status_code == 409


def test_sku_normalizado_y_no_vacio(client):
    r = _create(client, sku="  xy-9 ")
    assert r.status_code == 201
    assert r.json()["sku"] == "XY-9"
    assert _create(client, sku="   ").status_code == 422


def test_put_sku_de_otro_409_y_propio_200(client):
    _create(client, sku="AB-1")
    pid = _create(client, sku="CD-2").json()["id"]
    assert client.put(f"/products/{pid}", json=_payload(sku="ab-1")).status_code == 409
    assert client.get(f"/products/{pid}").json()["sku"] == "CD-2"
    r = client.put(f"/products/{pid}", json=_payload(sku="cd-2", name="Nuevo"))
    assert r.status_code == 200
    assert r.json()["sku"] == "CD-2"


def test_patch_sku_de_otro_409_y_normaliza(client):
    _create(client, sku="AB-1")
    pid = _create(client, sku="CD-2").json()["id"]
    assert client.patch(f"/products/{pid}", json={"sku": " ab-1"}).status_code == 409
    assert client.patch(f"/products/{pid}", json={"sku": "cd-2"}).status_code == 200
    r = client.patch(f"/products/{pid}", json={"sku": " ef-3 "})
    assert r.status_code == 200
    assert r.json()["sku"] == "EF-3"


def test_precio_invalido_422_en_post_put_patch(client):
    assert _create(client, price=0).status_code == 422
    assert _create(client, sku="ZZ-1", price=-3).status_code == 422
    pid = _create(client).json()["id"]
    assert client.put(f"/products/{pid}", json=_payload(price=-1)).status_code == 422
    assert client.patch(f"/products/{pid}", json={"price": 0}).status_code == 422
    assert client.get(f"/products/{pid}").json()["price"] == 1.5


def test_bulk_duplicado_dentro_del_lote_es_atomico(client):
    r = client.post("/products/bulk", json=[_payload(sku="N-1"), _payload(sku="M-2"), _payload(sku="n-1")])
    assert r.status_code == 409
    assert client.get("/products").json() == []


def test_bulk_duplicado_con_existente_es_atomico(client):
    _create(client, sku="AB-1")
    r = client.post("/products/bulk", json=[_payload(sku="NEW-1"), _payload(sku="ab-1")])
    assert r.status_code == 409
    assert len(client.get("/products").json()) == 1


def test_bulk_precio_invalido_es_atomico(client):
    r = client.post("/products/bulk", json=[_payload(sku="N-1"), _payload(sku="N-2", price=0)])
    assert r.status_code == 422
    assert client.get("/products").json() == []


def test_bulk_valido_normaliza(client):
    r = client.post("/products/bulk", json=[_payload(sku=" n-1"), _payload(sku="m-2 ")])
    assert r.status_code == 201
    assert [p["sku"] for p in r.json()] == ["N-1", "M-2"]


def test_eliminar_libera_el_sku(client):
    pid = _create(client, sku="AB-1").json()["id"]
    client.delete(f"/products/{pid}")
    assert _create(client, sku="ab-1").status_code == 201


def test_regresion_busqueda_y_categorias(client):
    _create(client, sku="ab-1", category="ferreteria", price=2)
    _create(client, sku="cd-2", category="pintura", price=4)
    _create(client, sku="ef-3", category="pintura", price=6)
    assert [p["sku"] for p in client.get("/products", params={"q": "cd"}).json()] == ["CD-2"]
    cats = {c["category"]: c for c in client.get("/categories").json()}
    assert cats["pintura"]["count"] == 2
    assert cats["pintura"]["avg_price"] == 5.0
    assert client.delete("/products/99").status_code == 404
