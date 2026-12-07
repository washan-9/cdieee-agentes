"""Pruebas ocultas de aceptación + regresión. El agente NUNCA las ve."""


def _setup(client, available=10, qty=4, customer="ana"):
    client.put("/stock/1", json={"available": available})
    return client.post("/reservations", json={"product_id": 1, "quantity": qty, "customer": customer}).json()["id"]


def _stock(client):
    s = client.get("/stock/1").json()
    return s["available"], s["reserved"], s["consumed"]


def test_cancelar_devuelve_stock_y_marca_estado(client):
    rid = _setup(client)
    r = client.delete(f"/reservations/{rid}")
    assert r.status_code == 200
    assert r.json()["status"] == "cancelled"
    assert client.get(f"/reservations/{rid}").json()["status"] == "cancelled"
    assert _stock(client) == (10, 0, 0)


def test_cancelar_inexistente_404(client):
    assert client.delete("/reservations/99").status_code == 404


def test_doble_cancelacion_409_sin_duplicar_stock(client):
    rid = _setup(client)
    client.delete(f"/reservations/{rid}")
    r = client.delete(f"/reservations/{rid}")
    assert r.status_code == 409
    assert r.json() == {"detail": "already_cancelled"}
    assert _stock(client) == (10, 0, 0)


def test_cancelar_confirmada_409(client):
    rid = _setup(client)
    client.post(f"/reservations/{rid}/confirm")
    r = client.delete(f"/reservations/{rid}")
    assert r.status_code == 409
    assert r.json() == {"detail": "already_confirmed"}
    assert _stock(client) == (6, 0, 4)


def test_confirmar_cancelada_409(client):
    rid = _setup(client)
    client.delete(f"/reservations/{rid}")
    r = client.post(f"/reservations/{rid}/confirm")
    assert r.status_code == 409
    assert r.json() == {"detail": "reservation_cancelled"}
    assert _stock(client) == (10, 0, 0)


def test_cancelacion_parcial(client):
    rid = _setup(client, qty=5)
    r = client.delete(f"/reservations/{rid}", params={"quantity": 2})
    assert r.status_code == 200
    assert r.json()["status"] == "active"
    assert r.json()["quantity"] == 3
    assert _stock(client) == (7, 3, 0)


def test_cancelacion_parcial_y_luego_confirmar(client):
    rid = _setup(client, qty=5)
    client.delete(f"/reservations/{rid}", params={"quantity": 2})
    client.post(f"/reservations/{rid}/confirm")
    assert _stock(client) == (7, 0, 3)


def test_cancelacion_parcial_por_el_total_cancela(client):
    rid = _setup(client, qty=5)
    r = client.delete(f"/reservations/{rid}", params={"quantity": 5})
    assert r.json()["status"] == "cancelled"
    assert _stock(client) == (10, 0, 0)


def test_cancelacion_parcial_invalida_422(client):
    rid = _setup(client, qty=5)
    assert client.delete(f"/reservations/{rid}", params={"quantity": 6}).status_code == 422
    assert client.delete(f"/reservations/{rid}", params={"quantity": 0}).status_code == 422
    assert _stock(client) == (5, 5, 0)


def test_filtro_por_estado(client):
    r1 = _setup(client, qty=1)
    r2 = client.post("/reservations", json={"product_id": 1, "quantity": 1, "customer": "luis"}).json()["id"]
    r3 = client.post("/reservations", json={"product_id": 1, "quantity": 1, "customer": "eva"}).json()["id"]
    client.delete(f"/reservations/{r1}")
    client.post(f"/reservations/{r2}/confirm")
    ids = lambda st: [r["id"] for r in client.get("/reservations", params={"status": st}).json()]
    assert ids("cancelled") == [r1]
    assert ids("confirmed") == [r2]
    assert ids("active") == [r3]
    assert client.get("/reservations", params={"status": "otro"}).status_code == 422


def test_stock_liberado_se_puede_reservar(client):
    rid = _setup(client, available=5, qty=5)
    client.delete(f"/reservations/{rid}")
    r = client.post("/reservations", json={"product_id": 1, "quantity": 5, "customer": "luis"})
    assert r.status_code == 201


def test_regresion_confirmacion_y_sin_stock(client):
    rid = _setup(client, available=3, qty=3)
    assert client.post(f"/reservations/{rid}/confirm").status_code == 200
    assert client.post(f"/reservations/{rid}/confirm").status_code == 409
    r = client.post("/reservations", json={"product_id": 1, "quantity": 1, "customer": "x"})
    assert r.status_code == 409
