"""Pruebas ocultas de aceptación + regresión. El agente NUNCA las ve."""


def _setup(client, available=10, qty=4):
    client.put("/stock/1", json={"available": available})
    return client.post("/reservations", json={"product_id": 1, "quantity": qty}).json()["id"]


def test_cancelar_devuelve_stock(client):
    rid = _setup(client)
    r = client.delete(f"/reservations/{rid}")
    assert r.status_code == 200
    assert client.get("/stock/1").json()["available"] == 10


def test_status_cancelado(client):
    rid = _setup(client)
    assert client.delete(f"/reservations/{rid}").json()["status"] == "cancelled"
    assert client.get(f"/reservations/{rid}").json()["status"] == "cancelled"


def test_cancelar_inexistente_404(client):
    assert client.delete("/reservations/99").status_code == 404


def test_doble_cancelacion_409(client):
    rid = _setup(client)
    client.delete(f"/reservations/{rid}")
    assert client.delete(f"/reservations/{rid}").status_code == 409


def test_stock_no_se_devuelve_dos_veces(client):
    rid = _setup(client)
    client.delete(f"/reservations/{rid}")
    client.delete(f"/reservations/{rid}")
    assert client.get("/stock/1").json()["available"] == 10


def test_reserva_nueva_status_active(client):
    client.put("/stock/1", json={"available": 10})
    r = client.post("/reservations", json={"product_id": 1, "quantity": 1})
    assert r.json()["status"] == "active"


def test_regresion_reserva_sin_stock_409(client):
    client.put("/stock/1", json={"available": 3})
    r = client.post("/reservations", json={"product_id": 1, "quantity": 5})
    assert r.status_code == 409
    assert client.get("/stock/1").json()["available"] == 3
