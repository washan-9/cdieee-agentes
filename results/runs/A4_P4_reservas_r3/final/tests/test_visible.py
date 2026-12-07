"""Pruebas visibles: solo comportamiento existente (regresión básica)."""


def _reserve(client, qty, customer="ana", pid=1):
    return client.post("/reservations", json={"product_id": pid, "quantity": qty, "customer": customer})


def test_fijar_y_consultar_stock(client):
    client.put("/stock/1", json={"available": 10})
    assert client.get("/stock/1").json() == {"product_id": 1, "available": 10, "reserved": 0, "consumed": 0}


def test_reserva_mueve_a_reservado(client):
    client.put("/stock/1", json={"available": 10})
    r = _reserve(client, 4)
    assert r.status_code == 201
    assert r.json()["status"] == "active"
    s = client.get("/stock/1").json()
    assert (s["available"], s["reserved"]) == (6, 4)


def test_reserva_sin_stock_409_y_producto_404(client):
    client.put("/stock/1", json={"available": 3})
    assert _reserve(client, 5).status_code == 409
    assert _reserve(client, 1, pid=9).status_code == 404


def test_confirmar(client):
    client.put("/stock/1", json={"available": 10})
    rid = _reserve(client, 4).json()["id"]
    assert client.post(f"/reservations/{rid}/confirm").json()["status"] == "confirmed"
    s = client.get("/stock/1").json()
    assert (s["available"], s["reserved"], s["consumed"]) == (6, 0, 4)


def test_listar_con_filtros(client):
    client.put("/stock/1", json={"available": 10})
    _reserve(client, 1, "ana")
    _reserve(client, 1, "luis")
    assert len(client.get("/reservations", params={"customer": "ana"}).json()) == 1
