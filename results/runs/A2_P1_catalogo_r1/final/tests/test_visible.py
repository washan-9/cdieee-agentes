"""Pruebas visibles: solo comportamiento existente (regresión básica)."""


def _payload(**kw):
    data = {"sku": "ABC-1", "name": "Tornillo", "price": 1.5, "category": "ferreteria"}
    data.update(kw)
    return data


def test_crear_y_obtener(client):
    r = client.post("/products", json=_payload())
    assert r.status_code == 201
    pid = r.json()["id"]
    assert client.get(f"/products/{pid}").json()["name"] == "Tornillo"


def test_filtros_y_paginacion(client):
    client.post("/products", json=_payload(sku="A-1", category="ferreteria", price=2))
    client.post("/products", json=_payload(sku="B-2", category="pintura", price=30))
    client.post("/products", json=_payload(sku="C-3", category="pintura", price=50, active=False))
    assert len(client.get("/products", params={"category": "PINTURA"}).json()) == 2
    assert len(client.get("/products", params={"only_active": True}).json()) == 2
    assert len(client.get("/products", params={"min_price": 10, "max_price": 40}).json()) == 1
    assert [p["sku"] for p in client.get("/products", params={"limit": 1, "offset": 1}).json()] == ["B-2"]


def test_patch_parcial(client):
    pid = client.post("/products", json=_payload()).json()["id"]
    r = client.patch(f"/products/{pid}", json={"name": "Tuerca"})
    assert r.status_code == 200
    assert r.json()["name"] == "Tuerca"
    assert r.json()["price"] == 1.5


def test_bulk_y_categorias(client):
    r = client.post("/products/bulk", json=[_payload(sku="A-1"), _payload(sku="B-2", category="pintura", price=3.5)])
    assert r.status_code == 201
    assert len(r.json()) == 2
    cats = client.get("/categories").json()
    assert [c["category"] for c in cats] == ["ferreteria", "pintura"]


def test_eliminar_y_404(client):
    pid = client.post("/products", json=_payload()).json()["id"]
    assert client.delete(f"/products/{pid}").status_code == 204
    assert client.get(f"/products/{pid}").status_code == 404
