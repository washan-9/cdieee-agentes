"""Pruebas visibles: solo comportamiento existente (regresión básica)."""


def test_fijar_y_consultar_stock(client):
    client.put("/stock/1", json={"available": 10})
    assert client.get("/stock/1").json() == {"product_id": 1, "available": 10}


def test_reserva_descuenta_stock(client):
    client.put("/stock/1", json={"available": 10})
    r = client.post("/reservations", json={"product_id": 1, "quantity": 4})
    assert r.status_code == 201
    assert client.get("/stock/1").json()["available"] == 6


def test_obtener_reserva(client):
    client.put("/stock/1", json={"available": 10})
    rid = client.post("/reservations", json={"product_id": 1, "quantity": 2}).json()["id"]
    r = client.get(f"/reservations/{rid}")
    assert r.status_code == 200
    assert r.json()["quantity"] == 2


def test_reserva_inexistente_404(client):
    assert client.get("/reservations/99").status_code == 404
