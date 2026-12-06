"""Pruebas ocultas de aceptación + regresión. El agente NUNCA las ve."""


def _payload(**kw):
    data = {"sku": "AB-1", "name": "Tornillo", "price": 1.5, "category": "ferreteria"}
    data.update(kw)
    return data


def test_sku_duplicado_exacto_409(client):
    assert client.post("/products", json=_payload()).status_code == 201
    assert client.post("/products", json=_payload()).status_code == 409


def test_sku_duplicado_otras_mayusculas_409(client):
    assert client.post("/products", json=_payload(sku="AB-1")).status_code == 201
    assert client.post("/products", json=_payload(sku="ab-1")).status_code == 409


def test_put_a_sku_de_otro_409(client):
    client.post("/products", json=_payload(sku="AB-1"))
    pid = client.post("/products", json=_payload(sku="CD-2")).json()["id"]
    r = client.put(f"/products/{pid}", json=_payload(sku="Ab-1"))
    assert r.status_code == 409
    assert client.get(f"/products/{pid}").json()["sku"] == "CD-2"


def test_put_con_su_mismo_sku_200(client):
    pid = client.post("/products", json=_payload(sku="AB-1")).json()["id"]
    r = client.put(f"/products/{pid}", json=_payload(sku="ab-1", name="Nuevo"))
    assert r.status_code == 200
    assert r.json()["name"] == "Nuevo"


def test_price_cero_422(client):
    assert client.post("/products", json=_payload(price=0)).status_code == 422


def test_price_negativo_422(client):
    assert client.post("/products", json=_payload(price=-3)).status_code == 422
    pid = client.post("/products", json=_payload()).json()["id"]
    assert client.put(f"/products/{pid}", json=_payload(price=-1)).status_code == 422


def test_sku_guardado_en_mayusculas(client):
    r = client.post("/products", json=_payload(sku="xy-9"))
    assert r.status_code == 201
    assert r.json()["sku"] == "XY-9"
    assert client.get(f"/products/{r.json()['id']}").json()["sku"] == "XY-9"


def test_regresion_crud(client):
    pid = client.post("/products", json=_payload()).json()["id"]
    assert client.get("/products").json()[0]["id"] == pid
    assert client.put(f"/products/{pid}", json=_payload(price=9.9)).json()["price"] == 9.9
    assert client.delete(f"/products/{pid}").status_code == 204
    assert client.get(f"/products/{pid}").status_code == 404
    assert client.delete(f"/products/{pid}").status_code == 404
