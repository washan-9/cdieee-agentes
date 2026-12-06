"""Pruebas visibles: solo comportamiento existente (regresión básica)."""


def _payload(**kw):
    data = {"sku": "ABC-1", "name": "Tornillo", "price": 1.5, "category": "ferreteria"}
    data.update(kw)
    return data


def test_crear_y_obtener(client):
    r = client.post("/products", json=_payload())
    assert r.status_code == 201
    pid = r.json()["id"]
    r = client.get(f"/products/{pid}")
    assert r.status_code == 200
    assert r.json()["name"] == "Tornillo"


def test_listar(client):
    client.post("/products", json=_payload(sku="A-1"))
    client.post("/products", json=_payload(sku="B-2"))
    r = client.get("/products")
    assert r.status_code == 200
    assert len(r.json()) == 2


def test_actualizar(client):
    pid = client.post("/products", json=_payload()).json()["id"]
    r = client.put(f"/products/{pid}", json=_payload(name="Tuerca"))
    assert r.status_code == 200
    assert r.json()["name"] == "Tuerca"


def test_eliminar_y_404(client):
    pid = client.post("/products", json=_payload()).json()["id"]
    assert client.delete(f"/products/{pid}").status_code == 204
    assert client.get(f"/products/{pid}").status_code == 404
